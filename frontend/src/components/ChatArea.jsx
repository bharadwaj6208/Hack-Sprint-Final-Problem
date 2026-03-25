import React, { useState, useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';

export default function ChatArea({ currentLang, currentTopic }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [sessionId] = useState(() => Math.random().toString(36).substring(7));
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const [prewritten, setPrewritten] = useState({});

  useEffect(() => {
    fetch('http://localhost:8000/chat/prewritten')
      .then(res => res.json())
      .then(data => setPrewritten(data))
      .catch(err => console.error('Error fetching prewritten QAs:', err));
  }, []);

  const handlePrewritten = (key) => {
    const item = prewritten[key];
    const userMsg = {
      role: 'user',
      content: item.question,
      timestamp: Date.now()
    };
    const botMsg = {
      role: 'bot',
      content: item.answer,
      timestamp: Date.now() + 1,
      response_hash: item.response_hash,
      sources: [{ source: item.source, excerpt: "Pre-verified canonical response." }]
    };
    setMessages(prev => [...prev, userMsg, botMsg]);
  };

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg = {
      role: 'user',
      content: input,
      timestamp: Date.now()
    };

    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsTyping(true);

    try {
      const response = await fetch('http://localhost:8000/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: input,
          language: currentLang,
          session_id: sessionId
        })
      });

      if (!response.ok) throw new Error('Network response was not ok');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let botMsg = {
        role: 'bot',
        content: '',
        sources: [],
        timestamp: Date.now()
      };

      setMessages(prev => [...prev, botMsg]);
      setIsTyping(false);

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n').filter(l => l.trim());

        for (const line of lines) {
          try {
            const data = JSON.parse(line);
            if (data.type === 'metadata') {
              setMessages(prev => {
                const last = [...prev];
                last[last.length - 1].sources = data.sources;
                return last;
              });
            } else if (data.type === 'content') {
              setMessages(prev => {
                const last = [...prev];
                last[last.length - 1].content += data.delta;
                return last;
              });
            } else if (data.type === 'hash') {
              setMessages(prev => {
                const last = [...prev];
                last[last.length - 1].response_hash = data.response_hash;
                return last;
              });
            }
          } catch (e) {
            console.error('Error parsing chunk:', e);
          }
        }
      }
    } catch (error) {
      console.error('Chat failed:', error);
      setIsTyping(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const autoResize = () => {
    const el = textareaRef.current;
    if (el) {
      el.style.height = '24px';
      el.style.height = el.scrollHeight + 'px';
    }
  };

  return (
    <main className="main">
      <div className="main-header">
        <div className="header-topic">{currentTopic} · Sacred Texts</div>
        <div className="header-meta">
          <div className="status-dot"></div>
          <span>Knowledge base active</span>
        </div>
      </div>

      <div className="messages-area">
        {messages.length === 0 && (
          <div className="welcome-block">
            <span className="welcome-om">ॐ</span>
            <div className="welcome-title">Namaste, Seeker</div>
            <div className="welcome-subtitle">Ask anything about Vedic wisdom — from the hymns of the Rig Veda to the philosophy of the Upanishads.</div>
            <div className="welcome-divider"><span>✦</span></div>
            <div className="quick-chips">
              <button className="chip" onClick={() => setInput("What is the meaning of Om?")}>What is the meaning of Om?</button>
              <button className="chip" onClick={() => setInput("Explain Dharma and Karma")}>Explain Dharma and Karma</button>
              <button className="chip" onClick={() => setInput("Who wrote the Vedas?")}>Who wrote the Vedas?</button>
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <MessageBubble key={i} message={m} />
        ))}

        {isTyping && (
          <div className="msg-row bot">
            <div className="msg-avatar">ॐ</div>
            <div className="typing-bubble">
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-section">
        <div className="prewritten-chips-row">
          {Object.keys(prewritten).map(key => (
            <button 
              key={key} 
              className="chip prewritten" 
              onClick={() => handlePrewritten(key)}
            >
              {prewritten[key].question}
            </button>
          ))}
        </div>
        <div className="input-wrapper">
          <textarea
            ref={textareaRef}
            className="chat-input"
            placeholder="Ask about Vedic texts, philosophy, Sanskrit…"
            rows="1"
            value={input}
            onChange={(e) => { setInput(e.target.value); autoResize(); }}
            onKeyDown={handleKeyDown}
          ></textarea>
          <button className="send-btn" onClick={handleSend} title="Send">➤</button>
        </div>
      </div>
    </main>
  );
}
