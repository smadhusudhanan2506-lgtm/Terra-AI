"""
TERRA AI - Reusable Integration Example: Crypto Trace AI
Connects blockchain transaction data, wallet heuristics,
illicit flow analysis, and risk scoring to TERRA AI.
"""

from terra_ai.client import TerraClient

class CryptoTraceAI:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.terra = TerraClient(base_url=base_url)
        self.session_id = "crypto_trace_session"

    def investigate_address(self, wallet_address: str, chain: str, tx_volume_usd: float, hops_from_mixer: int) -> str:
        prompt = (
            f"[CRYPTO TRACE FORENSICS]\n"
            f"Wallet: {wallet_address}\n"
            f"Chain: {chain}\n"
            f"30-Day Volume: ${tx_volume_usd:,.2f}\n"
            f"Mixer / Tumbler Hops: {hops_from_mixer}\n"
            f"Action: Score AML/CFT risk level (0-100) and identify suspicious structuring or peeling chains."
        )
        return self.terra.chat(prompt, session_id=self.session_id)

if __name__ == "__main__":
    crypto = CryptoTraceAI()
    print("=== [PROJECT: CRYPTO TRACE AI] ===")
    analysis = crypto.investigate_address(
        wallet_address="0x71C...4e8B",
        chain="Ethereum (ERC-20)",
        tx_volume_usd=450000.0,
        hops_from_mixer=1
    )
    print(f"CryptoTrace Forensics > {analysis}")

