import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';

function App() {
  const [currentLang, setLang] = useState('en');
  const [currentTopic, setTopic] = useState('Rig Veda');

  return (
    <div className="app-container">
      <Sidebar 
        currentLang={currentLang} 
        setLang={setLang} 
        currentTopic={currentTopic} 
        setTopic={setTopic} 
      />
      <ChatArea 
        currentLang={currentLang} 
        currentTopic={currentTopic} 
      />
    </div>
  );
}

export default App;
