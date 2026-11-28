
"""
TERRA AI - Reusable Integration Example: GridTwin Electricity Isolation
Connects smart grid electrical monitoring, substation telemetry,
fault isolation, and switchgear safety analysis to TERRA AI.
"""

from terra_ai.client import TerraClient

class GridTwinAI:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.terra = TerraClient(base_url=base_url)
        self.session_id = "gridtwin_session"

    def analyze_fault(self, feeder_id: str, current_amps: float, voltage_kv: float, breaker_status: str) -> str:
        grid_data = (
            f"[GRIDTWIN TELEMETRY ALERT]\n"
            f"Feeder: {feeder_id}\n"
            f"Load Current: {current_amps} A (Threshold: 450 A)\n"
            f"Line Voltage: {voltage_kv} kV (Nominal: 11.0 kV)\n"
            f"Breaker State: {breaker_status}\n"
            f"Action: Identify fault type and give immediate isolation switching procedure."
        )
        return self.terra.chat(grid_data, session_id=self.session_id)

if __name__ == "__main__":
    grid = GridTwinAI()
    print("=== [PROJECT: GRIDTWIN ELECTRICITY ISOLATION] ===")
    response = grid.analyze_fault(
        feeder_id="Feeder-07B (Industrial Zone)",
        current_amps=680.0,
        voltage_kv=8.2,
        breaker_status="CLOSED"
    )
    print(f"GridTwin Intelligence > {response}")

