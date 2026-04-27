import React from "react";
import Chatbot from "./components/Chatbot";
import "./App.css";

const App = () => {
    return (
        <div className="app-container">
            <h1 className="chatbot-heading">ZenBOT</h1>
            <Chatbot />
        </div>
    );
};

export default App;
