'use client';

import { useEffect, useRef } from 'react';
import { Network, Node, Edge, Options } from 'vis-network';
import { DataSet } from 'vis-data';
import 'vis-network/styles/vis-network.css';
import styles from './Graphinsert.module.css';

// 基础配置
const BASE_CONFIG = {
  nodeSize: 80,
  maxFontSize: 20,
  minFontSize: 12,
  colors: {
    text: '#343434',
    edge: '#848484',
    // 预定义节点颜色
    nodes: [
      '#FF9999', '#99FF99', '#9999FF', '#FFFF99', 
      '#FF99FF', '#99FFFF', '#FFB366', '#B366FF', 
      '#66FFB3', '#66B3FF'
    ]
  }
};

// 获取随机颜色
function getRandomColor() {
  const colors = BASE_CONFIG.colors.nodes;
  return colors[Math.floor(Math.random() * colors.length)];
}

// 生成深色版本
function darkenColor(color: string, amount: number = 0.7): string {
  const hex = color.replace('#', '');
  const r = parseInt(hex.slice(0, 2), 16);
  const g = parseInt(hex.slice(2, 4), 16);
  const b = parseInt(hex.slice(4, 6), 16);
  
  const dr = Math.floor(r * amount);
  const dg = Math.floor(g * amount);
  const db = Math.floor(b * amount);
  
  return `#${dr.toString(16).padStart(2, '0')}${dg.toString(16).padStart(2, '0')}${db.toString(16).padStart(2, '0')}`;
}

// 根据文本长度计算合适的字体大小
function calculateFontSize(text: string) {
  if (!text) return BASE_CONFIG.maxFontSize;
  const charWidth = BASE_CONFIG.nodeSize / 4;
  const calculatedSize = Math.floor(charWidth / text.length * 2.5);
  return Math.min(Math.max(calculatedSize, BASE_CONFIG.minFontSize), BASE_CONFIG.maxFontSize);
}

export default function KnowledgeGraph({ nodes, edges }: { nodes: Node[], edges: Edge[] }) {
  const networkRef = useRef<Network | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // 创建集合跟踪已使用的ID
    const usedIds = new Set();
    
    // 处理节点数据
    const nodesDataset = new DataSet(
      nodes.map(node => {
        const label = node.label || node.id?.toString() || '';
        const backgroundColor = getRandomColor();
        const borderColor = darkenColor(backgroundColor);
        
        // 处理重复ID
        let nodeId = node.id;
        if (usedIds.has(nodeId)) {
          nodeId = `${nodeId}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        }
        usedIds.add(nodeId);
        
        return {
          ...node,
          id: nodeId,
          label,
          size: BASE_CONFIG.nodeSize,
          shape: 'circle',
          borderWidth: 2,
          shadow: true,
          color: {
            background: backgroundColor,
            border: borderColor,
            highlight: {
              background: backgroundColor,
              border: borderColor
            }
          },
          font: {
            color: BASE_CONFIG.colors.text,
            size: calculateFontSize(label),
            face: 'arial',
            vadjust: 0,
            multi: false,
            align: 'center'
          },
          margin: {
            top: 8,
            right: 8,
            bottom: 8,
            left: 8
          }
        };
      })
    );

    // 处理边数据
    const edgesDataset = new DataSet(
      edges.map(edge => ({
        ...edge,
        label: edge.label || '',
        width: 1.5,
        color: {
          color: BASE_CONFIG.colors.edge,
          highlight: BASE_CONFIG.colors.edge,
          hover: BASE_CONFIG.colors.edge
        },
        font: {
          size: 12,
          color: BASE_CONFIG.colors.text,
          align: 'middle'
        },
        arrows: {
          to: { enabled: true, scaleFactor: 0.5 }
        }
      }))
    );

    // 网络图配置选项
    const options: Options = {
      nodes: {
        shape: 'dot',
        size: 16,
        font: {
          size: 12,
          color: '#ffffff'
        },
        borderWidth: 2,
        color: {
          background: '#97c2fc',
          border: '#2b7ce9'
        }
      },
      edges: {
        width: 2,
        color: '#848484',
        arrows: {
          to: {
            enabled: true,
            scaleFactor: 0.5
          }
        },
        font: {
          size: 12,
          color: '#ffffff'
        }
      },
      physics: {
        enabled: true,
        barnesHut: {
          gravitationalConstant: -2000,
          centralGravity: 0.3,
          springLength: 200,
          springConstant: 0.04,
          damping: 0.09,
          avoidOverlap: 0.1
        }
      },
      interaction: {
        dragNodes: true,
        dragView: true,
        zoomView: true,
        zoomSpeed: 1
      }
    };

    // 创建网络图实例
    networkRef.current = new Network(
      containerRef.current,
      { nodes: nodesDataset, edges: edgesDataset },
      options
    );

    // 清理函数
    return () => {
      if (networkRef.current) {
        networkRef.current.destroy();
      }
    };
  }, [nodes, edges]);

  return <div ref={containerRef} className={styles.container} />;
}
