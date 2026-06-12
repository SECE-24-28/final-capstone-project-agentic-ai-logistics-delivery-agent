import json
import os
import random

class RecoveryAgent:
    """
    Autonomous Recovery Agent
    Monitors delivery progress, detects delays, and reassigns routes using an LLM.
    """
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "dummy_key")
        
    def monitor_and_recover(self, drivers, orders, eta_predictions):
        """
        Analyzes the current state and triggers recovery if delays are found.
        """
        print("[Recovery Agent] Monitoring fleet status...")
        
        recovery_actions = []
        updates = []
        
        # Simple simulated delay detection
        delayed_drivers = [d for d in drivers if d.get('traffic_level') == 'High']
        
        for driver in delayed_drivers:
            driver_id = driver["driver_id"]
            driver_orders = [o for o in orders if o.get("driver_id") == driver_id and o.get("status") != "DELIVERED"]
            
            if not driver_orders:
                continue
                
            predicted_eta = eta_predictions.get(driver_id, 0)
            
            # If ETA is high, we simulate an LLM decision to reassign
            if predicted_eta > 60:
                print(f"[Recovery Agent] Detected severe delay for {driver_id}. Analyzing recovery options via Gemini LLM...")
                
                # Mocking a Gemini LLM response
                llm_response = self._call_gemini_llm(driver, driver_orders, drivers)
                
                if llm_response["action"] == "reassign":
                    target_driver = llm_response["target_driver"]
                    reassigned_order = llm_response["reassigned_order"]
                    
                    recovery_actions.append({
                        "time": "Just Now",
                        "agent": "Recovery Agent",
                        "action": "Reassigned Delivery",
                        "reason": llm_response["reason"],
                        "details": f"Reassigned {reassigned_order} from {driver_id} to {target_driver}",
                        "level": "Warning"
                    })
                    
                    # Store update intent
                    updates.append({
                        "order_id": reassigned_order,
                        "new_driver_id": target_driver
                    })
                    
        if not recovery_actions:
            print("[Recovery Agent] Fleet is operating within normal parameters. No recovery needed.")
            
        return {
            "recovery_actions": recovery_actions,
            "updates": updates
        }
        
    def _call_gemini_llm(self, delayed_driver, delayed_orders, all_drivers):
        """
        Mocks a call to the Gemini API for recovery decision making.
        In production, this would send a structured prompt to gemini-pro.
        """
        available_drivers = [d for d in all_drivers if d["driver_id"] != delayed_driver["driver_id"] and d.get("current_load", 0) < d.get("capacity", 12)]
        
        if not available_drivers or not delayed_orders:
            return {
                "action": "wait",
                "reason": "No available drivers to take the load."
            }
            
        # LLM decides to pick the driver with the lowest load
        best_alternative = min(available_drivers, key=lambda d: d.get("current_load", 0))
        order_to_move = delayed_orders[0]["order_id"]
        
        return {
            "action": "reassign",
            "target_driver": best_alternative["driver_id"],
            "reassigned_order": order_to_move,
            "reason": f"Driver {delayed_driver['driver_id']} delayed by traffic. Reassigning to {best_alternative['driver_id']} to meet SLA."
        }
