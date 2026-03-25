const hre = require("hardhat");

async function main() {
  console.log("Deploying VedicKnowledgeLog to Shardeum...");

  const VedicKnowledgeLog = await hre.ethers.getContractFactory("VedicKnowledgeLog");
  const contract = await VedicKnowledgeLog.deploy();

  await contract.waitForDeployment();

  const address = await contract.getAddress();
  console.log("VedicKnowledgeLog deployed to:", address);

  // We'll need to save this address for the backend
  const fs = require("fs");
  const path = require("path");
  const contractsDir = path.join(__dirname, "..", "backend", "contracts");
  
  if (!fs.existsSync(contractsDir)) {
    fs.mkdirSync(contractsDir, { recursive: true });
  }

  fs.writeFileSync(
    path.join(contractsDir, "contract_info.json"),
    JSON.stringify({ address: address }, null, 2)
  );
  
  console.log("Contract info saved to backend/contracts/contract_info.json");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
