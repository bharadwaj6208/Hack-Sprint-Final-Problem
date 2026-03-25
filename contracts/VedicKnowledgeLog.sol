// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title VedicKnowledgeLog
 * @dev Stores a tamper-proof log of every chatbot response hash on Shardeum.
 */
contract VedicKnowledgeLog {

    struct ResponseLog {
        bytes32 responseHash;   // SHA-256 of query+response+source
        string  sourceId;       // e.g. "Bhagavad_Gita_2.47"
        address contributor;    // wallet that submitted it
        uint256 timestamp;
    }

    ResponseLog[] public logs;
    mapping(bytes32 => bool) public hashExists;

    event ResponseLogged(bytes32 indexed hash, string sourceId, uint256 timestamp);

    function logResponse(
        bytes32 _hash,
        string memory _sourceId
    ) external {
        require(!hashExists[_hash], "Already logged");
        logs.push(ResponseLog(_hash, _sourceId, msg.sender, block.timestamp));
        hashExists[_hash] = true;
        emit ResponseLogged(_hash, _sourceId, block.timestamp);
    }

    function verify(bytes32 _hash) external view returns (bool, uint256) {
        if (!hashExists[_hash]) return (false, 0);
        // We could optimize this by storing the index in the mapping if needed
        for (uint i = 0; i < logs.length; i++) {
            if (logs[i].responseHash == _hash)
                return (true, logs[i].timestamp);
        }
        return (false, 0);
    }

    function totalLogs() external view returns (uint256) {
        return logs.length;
    }
}
