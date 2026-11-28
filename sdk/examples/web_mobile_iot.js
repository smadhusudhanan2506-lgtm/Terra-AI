/**
 * TERRA AI - Reusable Integration Example: Web, Mobile, and IoT (JavaScript)
 * Demonstrates streaming and synchronous integration using the official JS SDK.
 */

const { TerraClient } = require("../javascript/terra-client.js");

async function runDemo() {
  console.log("=== [TERRA AI JAVASCRIPT SDK DEMO] ===");
  const terra = new TerraClient({ baseURL: "http://localhost:8000" });

  try {
    // 1. Health & Model status
    const status = await terra.getModelStatus();
    console.log(`[*] Active Model: ${status.active_model}`);
    console.log(`[*] System RAM: ${status.system_resources.used_ram_gb} GB / ${status.system_resources.total_ram_gb} GB`);

    // 2. Chat Query
    console.log("\nSending query to TERRA...");
    const reply = await terra.chat({
      message: "Hey Terra! Confirm that the JavaScript SDK connection is working smoothly.",
    });
    console.log(`TERRA > ${reply}`);

    // 3. Save IoT or user preference
    await terra.saveMemory({
      key: "device_type",
      value: "IoT Edge Gateway - ESP32",
      category: "hardware",
    });
    console.log("[*] Device preference stored successfully.");
  } catch (error) {
    console.error("[!] Connection error:", error.message);
  }
}

if (require.main === module) {
  runDemo();
}

