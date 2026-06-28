import { useState } from 'react';
import { Image, FileAudio, Text, Send } from 'lucide-react';

export function QueryPanel({ onSubmit }: { onSubmit: (text: string, mode: string) => void }) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("local");
  
  return (
    <div className="bg-slate-800 p-4 rounded-lg shadow-lg">
      <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold text-emerald-400">Ask the Nexus</h2>
          <div className="flex gap-2">
             <button onClick={() => setMode("local")} className={`px-3 py-1 text-sm rounded ${mode === 'local' ? 'bg-emerald-600 text-white' : 'bg-slate-700 text-slate-300'}`}>Local</button>
             <button onClick={() => setMode("global")} className={`px-3 py-1 text-sm rounded ${mode === 'global' ? 'bg-emerald-600 text-white' : 'bg-slate-700 text-slate-300'}`}>Global</button>
          </div>
      </div>
      <div className="relative">
        <textarea 
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="w-full bg-slate-900 border border-slate-700 text-white p-3 rounded-lg pr-12 resize-none h-24 focus:outline-none focus:border-emerald-500"
          placeholder="Ask a question..."
        />
        <div className="absolute right-2 bottom-2 flex gap-2">
            <button className="p-2 text-slate-400 hover:text-emerald-400"><Image size={18} /></button>
            <button className="p-2 text-slate-400 hover:text-emerald-400"><FileAudio size={18} /></button>
            <button onClick={() => onSubmit(query, mode)} className="p-2 bg-emerald-600 rounded-full text-white hover:bg-emerald-500"><Send size={18} /></button>
        </div>
      </div>
    </div>
  )
}
