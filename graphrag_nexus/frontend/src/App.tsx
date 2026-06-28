import { useState } from 'react'
import { QueryPanel } from './components/QueryPanel'
import { AnswerPanel } from './components/AnswerPanel'
import { GraphExplorer } from './components/GraphExplorer'

function App() {
  const [answer, setAnswer] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  
  const [nodes, setNodes] = useState([
      { id: '1', name: 'AI', type: 'Concept' },
      { id: '2', name: 'Nausea', type: 'Disease' }
  ])
  
  const [edges, setEdges] = useState([
      { id: 'e1', source_entity_id: '1', target_entity_id: '2', type: 'CAUSES' }
  ])

  const handleQuery = async (text: string, mode: string) => {
    setLoading(true)
    
    try {
        const res = await fetch("http://localhost:8000/api/v1/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, mode })
        })
        const data = await res.json()
        setAnswer(data.answer)
    } catch (e) {
        setAnswer("Failed to connect to the Nexus API.")
    } finally {
        setLoading(false)
    }
  }

  return (
    <div className="min-h-screen p-8 max-w-6xl mx-auto flex flex-col gap-6">
      <header className="border-b border-slate-800 pb-4">
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">GraphRAG Nexus</h1>
          <p className="text-slate-400 mt-2">Production-grade Multimodal Retrieval-Augmented Generation</p>
      </header>
      
      <main className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1 flex flex-col gap-6">
             <QueryPanel onSubmit={handleQuery} />
             <AnswerPanel answer={answer} loading={loading} />
          </div>
          
          <div className="lg:col-span-2">
             <h2 className="text-lg font-semibold text-slate-300 mb-3">Graph Explorer</h2>
             <GraphExplorer nodes={nodes} edges={edges} />
          </div>
      </main>
    </div>
  )
}

export default App
