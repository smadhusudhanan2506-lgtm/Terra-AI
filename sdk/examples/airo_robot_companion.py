"""
TERRA AI - Reusable Integration Example: AIRO Flying Companion Robot
Connects the companion drone's telemetry and flight controller to TERRA AI
for voice guidance, battery monitoring, obstacle analysis, and path planning.
"""

from terra_ai.client import TerraClient

class AIRODroneController:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.terra = TerraClient(base_url=base_url)
        self.session_id = "airo_robot_session"

    def pre_flight_check(self, battery_pct: float, sensor_status: str) -> str:
        telemetry_prompt = (
            f"[SYSTEM TELEMETRY - AIRO DRONE]\n"
            f"Battery Level: {battery_pct}%\n"
            f"Sensors: {sensor_status}\n"
            f"Command: Run pre-flight verification and report readiness."
        )
        return self.terra.chat(telemetry_prompt, session_id=self.session_id)

    def plan_path(self, current_coords: tuple, target_coords: tuple, obstacles: list) -> str:
        prompt = (
            f"AIRO Drone Path Request: Navigate from {current_coords} to {target_coords}. "
            f"Detected obstacles at: {obstacles}. Compute the safest flight trajectory."
        )
        return self.terra.chat(prompt, session_id=self.session_id)

if __name__ == "__main__":
    airo = AIRODroneController()
    print("=== [PROJECT: AIRO FLYING COMPANION ROBOT] ===")
    report = airo.pre_flight_check(battery_pct=92.5, sensor_status="IMU OK, Optical Flow OK, ToF OK")
    print(f"AIRO Intelligence > {report}")

