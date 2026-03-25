import hashlib
import json
import os
import asyncio
from datetime import datetime
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

# ── Blockchain Config ──────────────────────────────────────────

RPC_URL = os.getenv("SHARDEUM_TESTNET_RPC", "https://api-mezame.shardeum.org")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
# This should be updated after deployment
CONTRACT_ADDRESS = os.getenv("VEDIC_CONTRACT_ADDRESS", "0x0000000000000000000000000000000000000000")

w3 = Web3(Web3.HTTPProvider(RPC_URL))

# Local registry for pre-verified canonical truths (e.g. prewritten Q&As)
TRUSTED_HASHES = set()

def register_trusted_hash(h: str):
    TRUSTED_HASHES.add(h)

# Manual ABI for VedicKnowledgeLog
ABI = [
  {
    "anonymous": False,
    "inputs": [
      {"indexed": True, "internalType": "bytes32", "name": "hash", "type": "bytes32"},
      {"indexed": False, "internalType": "string", "name": "sourceId", "type": "string"},
      {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"}
    ],
    "name": "ResponseLogged",
    "type": "event"
  },
  {
    "inputs": [
      {"internalType": "bytes32", "name": "_hash", "type": "bytes32"},
      {"internalType": "string", "name": "_sourceId", "type": "string"}
    ],
    "name": "logResponse",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  },
  {
    "inputs": [{"internalType": "bytes32", "name": "_hash", "type": "bytes32"}],
    "name": "verify",
    "outputs": [
      {"internalType": "bool", "name": "", "type": "bool"},
      {"internalType": "uint256", "name": "", "type": "uint256"}
    ],
    "stateMutability": "view",
    "type": "function"
  }
]

def get_contract():
    if not CONTRACT_ADDRESS or CONTRACT_ADDRESS == "0x0000000000000000000000000000000000000000":
        return None
    return w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

def hash_response(query: str, response: str, source: str) -> str:
    """Creates a unique SHA-256 hash for the response context."""
    payload = f"{query}|{response}|{source}|{datetime.utcnow().date()}"
    return "0x" + hashlib.sha256(payload.encode()).hexdigest()

def log_to_chain(response_hash: str, source_id: str) -> dict:
    """Submits the response hash to Shardeum."""
    if not PRIVATE_KEY:
        return {"error": "PRIVATE_KEY not set"}
    
    contract = get_contract()
    if not contract:
        return {"error": "Contract address not set"}

    try:
        account = w3.eth.account.from_key(PRIVATE_KEY)
        hash_bytes = bytes.fromhex(response_hash[2:])
        
        txn = contract.functions.logResponse(
            hash_bytes, source_id
        ).build_transaction({
            "from": account.address,
            "nonce": w3.eth.get_transaction_count(account.address),
            "gas": 200000,
            "gasPrice": w3.eth.gas_price,
        })
        
        signed = w3.eth.account.sign_transaction(txn, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)
        
        return {
            "tx_hash": tx_hash.hex(),
            "status": "verified" if receipt.status == 1 else "failed",
            "block": receipt.blockNumber
        }
    except Exception as e:
        print(f"Blockchain logging failed: {e}")
        return {"error": str(e)}

def verify_on_chain(response_hash: str) -> dict:
    """Checks if a hash is already logged on Shardeum or in the trusted registry."""
    # 1. Check local trusted registry first (instant)
    if response_hash in TRUSTED_HASHES:
        return {"verified": True, "timestamp": int(datetime.utcnow().timestamp()), "trusted": True}

    # 2. Check the real blockchain
    contract = get_contract()
    if not contract:
        return {"verified": False, "error": "Contract not configured"}
    
    try:
        hash_bytes = bytes.fromhex(response_hash[2:])
        exists, timestamp = contract.functions.verify(hash_bytes).call()
        return {"verified": exists, "timestamp": timestamp}
    except Exception as e:
        return {"verified": False, "error": str(e)}
