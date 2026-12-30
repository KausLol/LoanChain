// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

interface IDocumentRegistry {
    function verifyIntegrity(bytes32 _docId, bytes32 _docHash) external view returns (bool);
}

contract AIAttestation {
    address public owner;
    address public aiSigner;
    IDocumentRegistry public documentRegistry;

    bytes32 public constant DOMAIN_TYPEHASH = keccak256(
        "EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"
    );

    bytes32 public constant ATTESTATION_TYPEHASH = keccak256(
        "DocAttestation(bytes32 docId,bytes32 docHash,uint8 verdict,uint16 confidenceBps,bytes32 templateRef,bytes32 modelVersion,bytes32 explanationHash,uint256 nonce,uint256 deadline)"
    );

    bytes32 private immutable NAME_HASH = keccak256(bytes("LoanChainAI"));
    bytes32 private immutable VERSION_HASH = keccak256(bytes("1"));

    struct DocAttestation {
        bytes32 docId;
        bytes32 docHash;
        uint8 verdict;
        uint16 confidenceBps;
        bytes32 templateRef;
        bytes32 modelVersion;
        bytes32 explanationHash;
        uint256 nonce;
        uint256 deadline;
    }

    mapping(uint256 => bool) public usedNonces;

    mapping(bytes32 => DocAttestation) public latestAttestation;
    mapping(bytes32 => bool) public hasAttestation;

    mapping(bytes32 => DocAttestation[]) private attestationHistory;

    event DocumentAIAttested(
        bytes32 indexed docId,
        uint8 verdict,
        uint16 confidenceBps,
        bytes32 explanationHash,
        address indexed submitter,
        uint256 timestamp
    );

    event AISignerUpdated(address indexed oldSigner, address indexed newSigner);

    modifier onlyOwner() {
        require(msg.sender == owner, "AIAttestation: Only owner");
        _;
    }

    constructor(address _documentRegistry, address _aiSigner) {
        require(_documentRegistry != address(0), "AIAttestation: Zero document registry");
        require(_aiSigner != address(0), "AIAttestation: Zero AI signer");
        owner = msg.sender;
        documentRegistry = IDocumentRegistry(_documentRegistry);
        aiSigner = _aiSigner;
    }

    function setAISigner(address _newSigner) external onlyOwner {
        require(_newSigner != address(0), "AIAttestation: Zero address");
        address old = aiSigner;
        aiSigner = _newSigner;
        emit AISignerUpdated(old, _newSigner);
    }

    function setDocumentRegistry(address _registry) external onlyOwner {
        require(_registry != address(0), "AIAttestation: Zero address");
        documentRegistry = IDocumentRegistry(_registry);
    }

    function domainSeparator() public view returns (bytes32) {
        return keccak256(
            abi.encode(
                DOMAIN_TYPEHASH,
                NAME_HASH,
                VERSION_HASH,
                block.chainid,
                address(this)
            )
        );
    }

    function submitAttestation(
        DocAttestation calldata att,
        bytes calldata signature
    ) external {

        require(block.timestamp <= att.deadline, "AIAttestation: Attestation expired");

        require(!usedNonces[att.nonce], "AIAttestation: Nonce already used");
        usedNonces[att.nonce] = true;

        require(
            documentRegistry.verifyIntegrity(att.docId, att.docHash),
            "AIAttestation: Document hash mismatch or revoked"
        );

        bytes32 structHash = keccak256(
            abi.encode(
                ATTESTATION_TYPEHASH,
                att.docId,
                att.docHash,
                att.verdict,
                att.confidenceBps,
                att.templateRef,
                att.modelVersion,
                att.explanationHash,
                att.nonce,
                att.deadline
            )
        );

        bytes32 digest = keccak256(abi.encodePacked("\x19\x01", domainSeparator(), structHash));

        require(signature.length == 65, "AIAttestation: Invalid signature length");
        bytes32 r;
        bytes32 s;
        uint8 v;
        assembly {
            r := calldataload(signature.offset)
            s := calldataload(add(signature.offset, 32))
            v := byte(0, calldataload(add(signature.offset, 64)))
        }

        require(
            uint256(s) <= 0x7FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF5D57617F775B6159584C609677274530,
            "AIAttestation: Invalid signature s"
        );
        require(v == 27 || v == 28, "AIAttestation: Invalid signature v");

        address recovered = ecrecover(digest, v, r, s);
        require(recovered != address(0) && recovered == aiSigner, "AIAttestation: Invalid AI signer");

        latestAttestation[att.docId] = att;
        hasAttestation[att.docId] = true;
        attestationHistory[att.docId].push(att);

        emit DocumentAIAttested(
            att.docId,
            att.verdict,
            att.confidenceBps,
            att.explanationHash,
            msg.sender,
            block.timestamp
        );
    }

    function getLatestAttestation(bytes32 docId) external view returns (DocAttestation memory) {
        require(hasAttestation[docId], "AIAttestation: No attestation exists");
        return latestAttestation[docId];
    }

    function getAttestationHistoryLength(bytes32 docId) external view returns (uint256) {
        return attestationHistory[docId].length;
    }

    function getAttestationAt(bytes32 docId, uint256 index) external view returns (DocAttestation memory) {
        require(index < attestationHistory[docId].length, "AIAttestation: Index out of bounds");
        return attestationHistory[docId][index];
    }

    function bundleVerdict(bytes32[] calldata docIds) external view returns (uint8 verdict, uint256 attestedCount) {
        if (docIds.length == 0) return (1, 0);

        uint256 count = 0;
        bool allApproved = true;

        for (uint256 i = 0; i < docIds.length; i++) {
            bytes32 dId = docIds[i];
            if (hasAttestation[dId]) {
                count++;
                uint8 v = latestAttestation[dId].verdict;
                if (v == 2) {

                    return (2, count);
                }
                if (v != 0) {
                    allApproved = false;
                }
            } else {
                allApproved = false;
            }
        }

        if (count == docIds.length && allApproved) {
            return (0, count);
        }
        return (1, count);
    }
}
