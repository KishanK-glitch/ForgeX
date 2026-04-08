import os
from typing import TypedDict
from langgraph.graph import StateGraph, END

# 1. The Swarm's Memory
class AgentState(TypedDict):
    detections: list
    severity_score: int
    requires_dispatch: bool
    status_message: str

# 2. NODE: The Brain (Determines if we should actually call)
def analyze_threat_level(state: AgentState):
    print("[SWARM] Brain: Scanning for Edged/Blunt Weapons...")
    detections = state.get("detections", [])
    
    # If the list is not empty, a weapon is on screen.
    if len(detections) > 0:
        max_conf = max([d.get('confidence', 0) for d in detections])
        print(f"[ALERT] Weapon confirmed with {max_conf*100:.1f}% confidence!")
        
        return {
            "severity_score": 99, 
            "requires_dispatch": True, 
            "status_message": "CRITICAL: WEAPON DETECTED. DISPATCHING."
        }
            
    return {
        "severity_score": 0, 
        "requires_dispatch": False, 
        "status_message": "Sector Clear."
    }

# 3. NODE: The Mouth (Teammate's Twilio Logic)
def trigger_alerts(state: AgentState):
    if not state["requires_dispatch"]:
        return {"status_message": "Standby mode. No alert sent."}
    
    print(f"[SWARM] Code Red! Severity Score: {state['severity_score']}")
    
    try:
        # --- THIS IS THE INTEGRATION POINT ---
        # from triage.alert_gateway import call_security
        # call_security()
        
        print("[MOCK] Twilio Call Logic would execute here.") 
        # -------------------------------------
        return {"status_message": "Dispatch successful."}
    except Exception as e:
        return {"status_message": f"Dispatch Error: {str(e)}"}

# 4. Build the Graph
workflow = StateGraph(AgentState)
workflow.add_node("brain", analyze_threat_level)
workflow.add_node("mouth", trigger_alerts)

workflow.set_entry_point("brain")
workflow.add_edge("brain", "mouth")
workflow.add_edge("mouth", END)

swarm_app = workflow.compile()