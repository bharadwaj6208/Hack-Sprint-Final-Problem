import React from 'react';
import VerificationBadge from './VerificationBadge';

export default function MessageBubble({ message }) {
  const isBot = message.role === 'bot';

  // Simple formatter for <em> tags (VedicBot uses them for Sanskrit terms)
  const formatText = (text) => {
    if (!text) return '';
    // Handle <em> explicitly
    const parts = text.split(/(<em>.*?<\/em>)/g);
    return parts.map((part, i) => {
      if (part.startsWith('<em>')) {
        return <em key={i}>{part.replace(/<\/?em>/g, '')}</em>;
      }
      return part;
    });
  };

  return (
    <div className={`msg-row ${message.role}`}>
      <div className="msg-avatar">
        {isBot ? 'ॐ' : 'S'}
      </div>
      <div className="msg-body">
        <div className="msg-bubble">
          {formatText(message.content)}
          
          {message.quote && (
            <div className="quote-block">
              {message.quote.text}
              {message.quote.attr && <div className="quote-attribution">{message.quote.attr}</div>}
            </div>
          )}

          {isBot && message.sources && message.sources.length > 0 && (
            <div className="source-tags">
              {message.sources.map((src, i) => (
                <span key={i} className="source-tag" title={src.excerpt}>
                  {src.source}
                </span>
              ))}
            </div>
          )}

          {isBot && message.response_hash && (
            <VerificationBadge responseHash={message.response_hash} />
          )}
        </div>
        
        <div className="msg-time">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  );
}
