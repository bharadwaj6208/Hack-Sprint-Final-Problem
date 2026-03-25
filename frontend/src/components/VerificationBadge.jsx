import React, { useState, useEffect } from 'react';
import { ShieldCheck, Loader2, ExternalLink } from 'lucide-react';

export default function VerificationBadge({ responseHash }) {
  const [status, setStatus] = useState('pending'); // pending, verified, failed
  const [txHash, setTxHash] = useState(null);

  useEffect(() => {
    if (!responseHash) return;

    const checkVerification = async () => {
      try {
        const res = await fetch(`http://localhost:8000/chat/verify/${responseHash}`);
        const data = await res.json();
        
        if (data.verified) {
          setStatus('verified');
          setTxHash(data.tx_hash);
          return true;
        }
      } catch (e) {
        console.error("Verification poll failed", e);
      }
      return false;
    };

    // Initial check
    checkVerification();

    // Poll every 5 seconds until verified
    const poll = setInterval(async () => {
      const isVerified = await checkVerification();
      if (isVerified) clearInterval(poll);
    }, 5000);

    return () => clearInterval(poll);
  }, [responseHash]);

  if (status === 'verified') {
    return (
      <div className="verification-badge verified">
        <ShieldCheck size={14} className="icon" />
        <span>Authenticity Logged on Shardeum</span>
        {txHash && (
          <a 
            href={`https://explorer.shardeum.org/tx/${txHash}`} 
            target="_blank" 
            rel="noopener noreferrer"
            title="View on Explorer"
          >
            <ExternalLink size={12} />
          </a>
        )}
      </div>
    );
  }

  return (
    <div className="verification-badge pending">
      <Loader2 size={14} className="icon animate-spin" />
      <span>Securing on Shardeum...</span>
    </div>
  );
}
