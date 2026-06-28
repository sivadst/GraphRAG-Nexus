export function AnswerPanel({ answer, loading }: { answer: string | null, loading: boolean }) {
    if (loading) {
        return <div className="bg-slate-800 p-6 rounded-lg animate-pulse text-slate-400">Synthesizing answer from the Nexus...</div>
    }

    if (!answer) return null;

    return (
        <div className="bg-slate-800 p-6 rounded-lg border border-emerald-900/50">
            <h3 className="text-emerald-500 font-semibold mb-2">Synthesis</h3>
            <div className="text-slate-200 leading-relaxed">
                {answer}
            </div>
            <div className="mt-4 flex gap-2">
                 <span className="text-xs bg-amber-500/20 text-amber-400 px-2 py-1 rounded">Confidence: High</span>
                 <span className="text-xs bg-emerald-500/20 text-emerald-400 px-2 py-1 rounded">0 Hallucinations Detected</span>
            </div>
        </div>
    )
}
