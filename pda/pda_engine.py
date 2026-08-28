from grammar.grammar_rules import CFG_RULES, is_non_terminal, is_terminal

class PDAEngine:
    def __init__(self):
        self.start_state = "q0"
        self.parsing_state = "q1"
        self.accept_state = "q_accept"
        self.error_state = "q_error"
        self.start_symbol = "S"

    def validate_clause(self, tokens):
        """
        Validates a list of tokens using a PDA simulation.
        Uses BFS to find an accepting path.
        
        Returns:
            accepted (bool): True if the clause is valid, False otherwise.
            transition_log (list of dicts): The sequence of transitions.
            error_info (dict or None): Diagnostic details if rejected.
        """
        # A configuration is represented as:
        # (current_state, current_input_index, stack_tuple, path_log)
        # where path_log is a list of steps taken to reach this configuration.
        
        initial_log = []
        # Configuration queue
        queue = [(self.start_state, 0, (), initial_log)]
        
        # Keep track of all visited configurations in the parsing state to locate the error
        visited_configs = []
        
        # Max steps to prevent any infinite loops (safety measure)
        max_steps = 10000
        steps_count = 0
        
        accepting_config = None
        
        while queue and steps_count < max_steps:
            steps_count += 1
            state, idx, stack, path_log = queue.pop(0)
            
            # Record config for error diagnosis if it's in the parsing state
            if state == self.parsing_state:
                visited_configs.append((state, idx, stack, path_log))
            
            # 1. Start State Transition (q0 -> q1)
            if state == self.start_state:
                step_log = {
                    "step": len(path_log) + 1,
                    "state": self.start_state,
                    "input_symbol": tokens[idx] if idx < len(tokens) else "ε",
                    "stack": "Empty",
                    "action": f"PUSH {self.start_symbol} (Start symbol)",
                    "next_state": self.parsing_state,
                    "input_index": idx
                }
                new_log = path_log + [step_log]
                new_stack = (self.start_symbol,)
                queue.append((self.parsing_state, idx, new_stack, new_log))
                continue
                
            # 2. Accept State Transition (Stack empty and input fully read)
            if state == self.parsing_state and len(stack) == 0:
                if idx == len(tokens):
                    step_log = {
                        "step": len(path_log) + 1,
                        "state": self.parsing_state,
                        "input_symbol": "ε",
                        "stack": "Empty",
                        "action": "ACCEPT (Stack empty & input consumed)",
                        "next_state": self.accept_state,
                        "input_index": idx
                    }
                    accepting_config = (self.accept_state, idx, (), path_log + [step_log])
                    break # We found a valid accepting path!
                else:
                    # Input remaining but stack empty. Configuration dies.
                    continue
            
            # 3. Parsing State (q1)
            if state == self.parsing_state and len(stack) > 0:
                top = stack[0]
                rest = stack[1:]
                current_token = tokens[idx] if idx < len(tokens) else None
                
                # Case A: Top of stack is a Non-Terminal
                if is_non_terminal(top):
                    # Special Dynamic Token Matching: NUMBER
                    if top == "NUMBER":
                        if current_token and current_token.isdigit():
                            # Match found! NUMBER expands to the current input token
                            step_log = {
                                "step": len(path_log) + 1,
                                "state": self.parsing_state,
                                "input_symbol": current_token,
                                "stack": " → ".join(stack),
                                "action": f"POP NUMBER, PUSH '{current_token}' (Dynamic number matching)",
                                "next_state": self.parsing_state,
                                "input_index": idx
                            }
                            new_stack = (current_token,) + rest
                            queue.append((self.parsing_state, idx, new_stack, path_log + [step_log]))
                        # If not digits, this branch cannot expand NUMBER and dies.
                        continue
                    
                    # Normal Production Rule expansions
                    expansions = CFG_RULES.get(top, [])
                    for prod in expansions:
                        prod_str = " ".join(prod)
                        step_log = {
                            "step": len(path_log) + 1,
                            "state": self.parsing_state,
                            "input_symbol": current_token if current_token else "ε",
                            "stack": " → ".join(stack),
                            "action": f"POP {top}, PUSH {prod_str}",
                            "next_state": self.parsing_state,
                            "input_index": idx
                        }
                        # Push production to stack (in reverse order so first element is on top)
                        new_stack = tuple(prod) + rest
                        queue.append((self.parsing_state, idx, new_stack, path_log + [step_log]))
                
                # Case B: Top of stack is a Terminal
                else:
                    if current_token and top.lower() == current_token.lower():
                        # Match! Pop terminal from stack and consume token
                        step_log = {
                            "step": len(path_log) + 1,
                            "state": self.parsing_state,
                            "input_symbol": current_token,
                            "stack": " → ".join(stack),
                            "action": f"MATCH '{current_token}' (Read input, pop terminal)",
                            "next_state": self.parsing_state,
                            "input_index": idx
                        }
                        new_stack = rest
                        queue.append((self.parsing_state, idx + 1, new_stack, path_log + [step_log]))
                    else:
                        # Terminal mismatch or ran out of input. Branch dies.
                        continue

        if accepting_config:
            return True, accepting_config[3], None
        
        # If we get here, the input was rejected.
        # Diagnose error using the configuration that consumed the most tokens.
        error_info = self._diagnose_error(tokens, visited_configs)
        
        # Construct the transition log up to the point of failure
        best_failed_log = []
        if error_info and "failure_config" in error_info:
            best_failed_log = list(error_info["failure_config"][3])
            
            # Add an error step to the log
            error_step = {
                "step": len(best_failed_log) + 1,
                "state": self.parsing_state,
                "input_symbol": error_info["unexpected_token"],
                "stack": " → ".join(error_info["stack_state"]) if error_info["stack_state"] else "Empty",
                "action": f"REJECT: Unexpected token '{error_info['unexpected_token']}'",
                "next_state": self.error_state,
                "input_index": error_info["error_index"]
            }
            best_failed_log.append(error_step)
            
        return False, best_failed_log, error_info

    def _diagnose_error(self, tokens, visited_configs):
        """
        Finds the configuration that processed the most tokens and failed.
        Identifies the expected next symbols and unexpected token.
        """
        if not visited_configs:
            return {
                "error_index": 0,
                "unexpected_token": tokens[0] if tokens else "ε",
                "expected_symbols": [self.start_symbol],
                "stack_state": (),
                "failure_config": (self.start_state, 0, (), [])
            }
            
        # Sorting key for "best failed configuration":
        # 1. Primary: highest input_index (most tokens consumed)
        # 2. Secondary: smallest stack size (closest to completion)
        # 3. Tertiary: terminal on top of the stack (concrete prediction)
        def sort_key(cfg):
            state, idx, stack, log = cfg
            stack_size = len(stack)
            top_is_terminal = 1 if stack and is_terminal(stack[0]) else 0
            return (idx, -stack_size, top_is_terminal)
            
        best_cfg = max(visited_configs, key=sort_key)
        state, idx, stack, log = best_cfg
        
        unexpected_token = tokens[idx] if idx < len(tokens) else "EOF"
        
        expected_symbols = []
        if stack:
            top = stack[0]
            if is_terminal(top):
                expected_symbols = [top]
            else:
                # If it's a non-terminal, list its possible direct expansions
                # or first-set terminals. For educational simplicity, we list the
                # non-terminal name itself or expand its direct productions.
                expected_symbols = [top]
        else:
            expected_symbols = ["EOF"] # Stack empty, expected end of input
            
        return {
            "error_index": idx,
            "unexpected_token": unexpected_token,
            "expected_symbols": expected_symbols,
            "stack_state": stack,
            "failure_config": best_cfg
        }
