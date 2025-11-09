"use client";
"use material";

import dynamic from 'next/dynamic';

const MdIcon = dynamic(
  () => import('react-material-web').then((mod) => mod.MdIcon),
  { ssr: false }
);

const MdLinearProgress = dynamic(
  () => import('react-material-web').then((mod) => mod.MdLinearProgress),
  { ssr: false }
);

import SidebarControllerWrapper from "../../sidebar/sidebarControllerWrapper";
import FileUpload from "../custom-character/FileUpload";
import { RenderModel } from "../rendergraph"
import styles from "./knowledgeGraphForm.module.css";
import { useRef, useState } from "react";
import { AddEntity } from "../AddEntity";
import { DeleteEntity } from "../DeleteEntity";
import { AddRelation } from "../AddRelation";
import KnowledgeGraph from "../Graphinsert";
import { Node, Edge } from 'vis-network';
import { getApiUrl } from "@/app/lib/config/api";

type UploadState = "idle" | "uploading" | "success" | "error";
type ActiveTab = "upload" | "addEntity" | "addRelation" | "deleteEntity";

interface GraphData {
  nodes: Node[];
  edges: Edge[];
}

export default function KnowledgeGraphForm({
  onSubmit,
}: {
  onSubmit?: (formData: FormData) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState<UploadState>("idle");
  const [activeTab, setActiveTab] = useState<ActiveTab>("upload");
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [formValidState, setFormValidState] = useState(false);
  const addEntityRef = useRef<any>(null);
  const addRelationRef = useRef<any>(null);
  const deleteEntityRef = useRef<any>(null);

  // 处理表单验证状态变化
  const handleValidityChange = (isValid: boolean) => {
    setFormValidState(isValid);
  };

  const switchButtonState = (isUploading: boolean) => {
    setUploading(isUploading ? "uploading" : "idle");
  };

  // 获取提交按钮禁用状态
  const isSubmitDisabled = () => {
    if (uploading === "uploading") return true;
    
    switch(activeTab) {
      case 'upload':
        return !file;
      case 'addEntity':
        return !formValidState;
      case 'addRelation':
        return !formValidState;
      case 'deleteEntity':
        return !formValidState;
      default:
        return false;
    }
  };

  // 获取提交按钮文本
  const getSubmitButtonText = () => {
    if (uploading === "uploading") return "提交中...";
    
    switch(activeTab) {
      case 'upload':
        return "上传文件";
      case 'addEntity':
        return "添加实体";
      case 'addRelation':
        return "添加关系";
      case 'deleteEntity':
        return "删除实体";
      default:
        return "提交";
    }
  };

  // 处理提交按钮点击
  const handleSubmit = async () => {
    switch(activeTab) {
      case 'upload':
        await uploadKnowledgeGraph();
        break;
      case 'addEntity':
        if (addEntityRef.current) {
          try {
            await addEntityRef.current.handleInsert();
          } finally {
            setUploading("idle");
          }
        }
        break;
      case 'addRelation':
        if (addRelationRef.current) {
          try {
            await addRelationRef.current.handleInsert();
          } finally {
            setUploading("idle");
          }
        }
        break;
      case 'deleteEntity':
        if (deleteEntityRef.current) {
          try {
            await deleteEntityRef.current.handleDelete();
          } finally {
            setUploading("idle");
          }
        }
        break;
      default:
        break;
    }
  };

  // 渲染Tab内容
  const renderTabContent = () => {
    switch(activeTab) {
      case 'upload':
        return (
          <div>
            <FileUpload type="text" passFile={setFile} />
            {uploading === "uploading" && (
              <MdLinearProgress indeterminate>正在上传...</MdLinearProgress>
            )}
          </div>
        );
      case 'addEntity':
        return <AddEntity ref={addEntityRef} onValidityChange={handleValidityChange} onSwitchButtonState={switchButtonState}/>;
      case 'addRelation':
        return <AddRelation ref={addRelationRef} onValidityChange={handleValidityChange} onSwitchButtonState={switchButtonState}/>;
      case 'deleteEntity':
        return <DeleteEntity ref={deleteEntityRef} onValidityChange={handleValidityChange} onSwitchButtonState={switchButtonState}/>;
      default:
        return null;
    }
  };

  // 渲染提交按钮
  const renderSubmitButton = () => {
    const disabled = isSubmitDisabled();
    return (
      <button
        className={styles["deal-header-submit"]}
        onClick={handleSubmit}
        disabled={disabled}
      >
        {getSubmitButtonText()}
      </button>
    );
  };

  async function uploadKnowledgeGraph() {
    setUploading("uploading");

    if (!file) {
      setUploading("error");
      return;
    }

    const formdata = new FormData();
    formdata.append("file", file);

    try {
      const apiUrl = getApiUrl("/upload_book", "knowledge");
      console.log("🔍 [DEBUG] 上传 URL:", apiUrl);
      console.log("🔍 [DEBUG] getApiUrl 函数:", getApiUrl);
      console.log("🔍 [DEBUG] 调用参数:", "/upload_book", "knowledge");
      
      const response = await fetch(
        apiUrl,
        { method: "POST", body: formdata }
      );

      if (!response.ok) {
        setUploading("error");
        return;
      }

      setUploading("success");
      
      // 上传成功后自动生成知识图谱
      await renderKnowledgeGraph();
    } catch (error) {
      setUploading("error");
    }
  }

  async function renderKnowledgeGraph() {
    try {
      // 先生成图谱
      const generateResponse = await fetch(getApiUrl("/generate-graph", "knowledge"));
      if (!generateResponse.ok) return;
      
      // 然后获取图谱数据
      const graphResponse = await fetch(getApiUrl("/render-graph", "knowledge"));
      if (graphResponse.ok) {
        const data = await graphResponse.json();
        setGraphData(data);
      }
    } catch (error) {
      console.error("生成图谱过程中发生错误");
    }
  }

  return (
    <div>
      <header className={styles.header}>
        <MdIcon className={styles.neurology}>neurology</MdIcon>
        <div className={styles.title}>
          <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
          <h2>知识图谱构建</h2>
        </div>
        <div className={styles["action-finish"]}>
          <RenderModel onClick={renderKnowledgeGraph} />
        </div>
      </header>
      
      <main className={styles.knowledgeContainer}>
        <div className={styles["box-header"]}>知识图谱</div>
        <div className={styles["container-inbox"]}>
        {graphData ? (  
          <KnowledgeGraph   
            nodes={graphData.nodes}   
            edges={graphData.edges}   
          />  
        ) : (  
            <div className={styles.emptyGraph}>
              <MdIcon className={styles.graphIcon}>account_tree</MdIcon>
              <p>上传文件或添加实体关系以生成知识图谱</p>
            </div>
          )}
        </div>
      </main>
      
      <header className={styles.sheader}></header>
      
      <main className={styles.deal}>
        <div className={styles["deal-header"]}>
          <button 
            className={`${styles["deal-header-tab"]} ${activeTab === 'upload' ? styles.active : ''}`}
            onClick={() => setActiveTab('upload')}
          >
            文档上传
          </button>
          <button 
            className={`${styles["deal-header-tab"]} ${activeTab === 'addEntity' ? styles.active : ''}`}
            onClick={() => setActiveTab('addEntity')}
          >
            添加实体
          </button>
          <button 
            className={`${styles["deal-header-tab"]} ${activeTab === 'addRelation' ? styles.active : ''}`}
            onClick={() => setActiveTab('addRelation')}
          >
            添加关系
          </button>
          <button 
            className={`${styles["deal-header-tab"]} ${activeTab === 'deleteEntity' ? styles.active : ''}`}
            onClick={() => setActiveTab('deleteEntity')}
          >
            删除实体
          </button>
          {renderSubmitButton()}
        </div>
        
        <div className={styles["divider"]}></div>
        
        <div className={styles["deal-content"]}>
          {renderTabContent()}
        </div>
      </main>
    </div>
  );
}
