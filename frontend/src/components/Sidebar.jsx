import React from 'react';

const LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'hi', name: 'हिन्दी' },
  { code: 'sa', name: 'संस्कृत' },
  { code: 'ta', name: 'தமிழ்' },
  { code: 'te', name: 'తెలుగు' },
  { code: 'bn', name: 'বাংলা' },
];

const TOPICS = [
  'Rig Veda', 'Bhagavad Gita', 'Upanishads', 'Atharva Veda', 
  'Puranas', 'Sanskrit Grammar', 'Ayurveda', 'Vedic Philosophy'
];

export default function Sidebar({ currentLang, setLang, currentTopic, setTopic }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <span className="logo-om">ॐ</span>
        <div className="logo-name">Vākya</div>
        <div className="logo-tagline">Vedic Knowledge Oracle</div>
      </div>

      <div className="lang-section">
        <div className="lang-label">Language / भाषा</div>
        <div className="lang-grid">
          {LANGUAGES.map(lang => (
            <button 
              key={lang.code}
              className={`lang-btn ${currentLang === lang.code ? 'active' : ''}`}
              onClick={() => setLang(lang.code)}
            >
              {lang.name}
            </button>
          ))}
        </div>
      </div>

      <div className="topics-section">
        <div className="section-label">Sacred Texts</div>
        {TOPICS.map(topic => (
          <div 
            key={topic}
            className={`topic-item ${currentTopic === topic ? 'active' : ''}`}
            onClick={() => setTopic(topic)}
          >
            <div className="topic-dot"></div>
            <span className="topic-name">{topic}</span>
          </div>
        ))}
      </div>

      <div className="shloka-card">
        <div className="shloka-title">Shloka of the Day</div>
        <div className="shloka-text">तमसो मा ज्योतिर्गमय।<br />मृत्योर्मा अमृतं गमय॥</div>
        <div className="shloka-source">— Brihadaranyaka Upanishad 1.3.28</div>
      </div>
    </aside>
  );
}
