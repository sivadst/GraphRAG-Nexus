import { useState, useCallback } from 'react';
import CytoscapeComponent from 'react-cytoscapejs';
import cytoscape from 'cytoscape';

interface GraphExplorerProps {
  nodes: any[];
  edges: any[];
  onNodeClick?: (nodeId: string) => void;
}

export function GraphExplorer({ nodes, edges, onNodeClick }: GraphExplorerProps) {
  const elements = [
    ...nodes.map(n => ({ data: { id: n.id, label: n.name, type: n.type } })),
    ...edges.map(e => ({ data: { source: e.source_entity_id, target: e.target_entity_id, label: e.type } }))
  ];

  const layout = { name: 'cose', padding: 30 };

  const style: cytoscape.Stylesheet[] = [
    {
      selector: 'node',
      style: {
        'label': 'data(label)',
        'background-color': '#10b981', // emerald-500
        'color': '#fff',
        'text-valign': 'center',
        'text-halign': 'center',
        'font-size': '10px'
      }
    },
    {
      selector: 'edge',
      style: {
        'width': 2,
        'line-color': '#475569',
        'target-arrow-color': '#475569',
        'target-arrow-shape': 'triangle',
        'curve-style': 'bezier',
        'label': 'data(label)',
        'font-size': '8px',
        'color': '#94a3b8',
        'text-rotation': 'autorotate'
      }
    }
  ];

  const handleCy = useCallback((cy: cytoscape.Core) => {
    cy.on('tap', 'node', (evt) => {
      if (onNodeClick) onNodeClick(evt.target.id());
    });
  }, [onNodeClick]);

  return (
    <div className="w-full h-[500px] border border-slate-700 rounded-lg overflow-hidden bg-slate-800">
      <CytoscapeComponent 
        elements={elements} 
        style={{ width: '100%', height: '100%' }} 
        stylesheet={style}
        layout={layout}
        cy={handleCy}
      />
    </div>
  );
}
