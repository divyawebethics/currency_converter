
import { useState } from "react";

export const ChatBox = () => {
  const [input, setInput] = useState("")
  const [messages, setMessages] = useState<{ role: string, content: string}[]>([])


  const sendMessage = async (e: React.FormEvent) =>{
    e.preventDefault()
    const userMsg =  {role: "user", content: input}
    setMessages([...messages, userMsg])
    setInput("");

    const res = await fetch("http://127.0.0.1:8000/chat", {
        method: 'POST', 
        headers: {"Content-type": "application/json"},
        body: JSON.stringify({message: input, history: messages})
    })
    const data = await res.json()
    const botMsg = {role: "assistant", content: data.message}
    setMessages((m) => [...m, botMsg])
  }
  return (
    <div className="flex flex-col items-center mt-10 p-6 bg-white rounded-2xl shadow-lg w-[450px] mx-auto">
      <h1 className="text-2xl text-gray-500 font-bold mb-4">Currency Chatbot</h1>
      <div className="w-full h-[400px] overflow-y-auto border p-3 rounded bg-gray-50">
        {messages.map((msg, i) => (
          <div key={i} className={`my-2 ${msg.role === "user" ? "text-blue-600 text-right" : "text-gray-800 text-left"}`}>
            <b>{msg.role === "user" ? "You" : "Bot"}:</b> {msg.content}
          </div>
        ))}
      </div>

      <form onSubmit={sendMessage} className="flex w-full mt-4">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          className="flex-1 border text-gray-600 p-2 rounded-l"
        />
        <button className="bg-blue-600 text-white px-4 rounded-r hover:bg-blue-700">Send</button>
      </form>
    </div>
  );
};
