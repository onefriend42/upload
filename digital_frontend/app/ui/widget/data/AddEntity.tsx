"use client";

import { useState, forwardRef, useImperativeHandle, useEffect } from 'react';
import styles from './AddEntity.module.css';
import toast, { Toaster } from "react-hot-toast";
import { motion, AnimatePresence } from "framer-motion";
import ReactModal from "react-modal";
import { getApiUrl } from "@/app/lib/config/api";

// 添加类型断言，忽略类型错误
const ModalComponent = ReactModal as any;

interface EntityData {
  entity_name: string;
  entity_type: string;
  description: string;
  source_id: string;
}

interface KnowledgeGraphData {
  entities: EntityData[];
  relationships: any[];
  chunks: any[];
}

// 模态窗口自定义样式
const jsonExampleCustomStyles = {
  content: {
    top: "50%",
    left: "50%",
    right: "auto",
    bottom: "auto",
    transform: "translate(-50%, -50%)",
    padding: "16px",
    backgroundColor: "transparent",
    border: "none",
    width: "fit-content",
    height: "fit-content",
    overflow: "hidden",
  },
};

export const AddEntity = forwardRef((props: { 
  onValidityChange?: (isValid: boolean) => void;
  onSwitchButtonState?: (isUploading: boolean) => void;
}, ref) => {
  const [inputMode, setInputMode] = useState<'json' | 'form'>('form');
  const [jsonData, setJsonData] = useState('');
  const [formData, setFormData] = useState<EntityData>({
    entity_name: '',
    entity_type: '',
    description: '',
    source_id: ''
  });
  const [formValid, setFormValid] = useState(false);
  const [jsonExampleVisible, setJsonExampleVisible] = useState(false);
  
  // JSON示例内容
  const jsonExample = `{
  "entities": [
    {
      "entity_name": "CompanyA",
      "entity_type": "Organization",
      "description": "A major technology company",
      "source_id": "Source1"
    },
    {
      "entity_name": "ProductX",
      "entity_type": "Product",
      "description": "A popular product developed by CompanyA",
      "source_id": "Source1"
    }
  ],
  "relationships": [
    {
      "src_id": "CompanyA",
      "tgt_id": "ProductX", 
      "description": "CompanyA develops ProductX",
      "keywords": "develop, produce",
      "weight": 1.0,
      "source_id": "Source1"
    }
  ],
  "chunks": [
    {
      "content": "ProductX, developed by CompanyA, has revolutionized the market with its cutting-edge features.",
      "source_id": "Source1"
    }
  ]
}`;

  // 打开JSON示例弹窗
  const openJsonExample = () => {
    setJsonExampleVisible(true);
  };

  // 关闭JSON示例弹窗
  const closeJsonExample = () => {
    setJsonExampleVisible(false);
  };

  // 使用示例JSON
  const useJsonExample = () => {
    setJsonData(jsonExample);
    validateJsonData(jsonExample);
    closeJsonExample();
  };

  // 验证表单数据是否完整
  const validateFormData = (data: EntityData) => {
    const isValid = Boolean(
      data.entity_name.trim() && 
      data.entity_type.trim() && 
      data.description.trim() && 
      data.source_id.trim()
    );
    setFormValid(isValid);
    props.onValidityChange?.(isValid);
    return isValid;
  };

  // 验证JSON数据是否有值（不验证格式）
  const validateJsonData = (jsonStr: string) => {
    const isValid = !!jsonStr && jsonStr.trim().length > 0;
    props.onValidityChange?.(isValid);
    return isValid;
  };

  // 暴露方法和状态给父组件
  useImperativeHandle(ref, () => ({
    handleInsert,
    clearFormData,
    isValid: () => formValid,
    inputMode: () => inputMode,
    jsonData: () => jsonData
  }), [formValid, inputMode, jsonData]);

  const clearFormData = () => {
    setFormData({
      entity_name: '',
      entity_type: '',
      description: '',
      source_id: ''
    });
  }

  const handleJsonChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newValue = e.target.value;
    setJsonData(newValue);
    validateJsonData(newValue);
  };

  const handleFormChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    const newFormData = {
      ...formData,
      [name]: value
    };
    setFormData(newFormData);
    validateFormData(newFormData);
  };

  // 切换输入模式时重新验证
  const handleModeSwitch = (mode: 'json' | 'form') => {
    setInputMode(mode);
    if (mode === 'form') {
      validateFormData(formData);
    } else {
      validateJsonData(jsonData);
    }
  };

  const validateKGData = (data: string): KnowledgeGraphData | null => {
    try {
      const parsedData = JSON.parse(data);
      
      // 检查实体数组是否存在且不为空
      if (!Array.isArray(parsedData.entities) || parsedData.entities.length === 0) {
        console.error('实体数据格式无效: 实体数组为空或不存在');
        return null;
      }
      
      // 验证每个实体的必填字段
      for (const entity of parsedData.entities) {
        if (!entity.entity_name || !entity.entity_type || !entity.description || !entity.source_id) {
          console.error('实体数据缺少必填字段:', entity);
          return null;
        }
      }
      
      // 确保 relationships 和 chunks 存在，如果不存在则提供默认值
      if (!Array.isArray(parsedData.relationships)) {
        parsedData.relationships = [];
      }
      
      if (!Array.isArray(parsedData.chunks)) {
        parsedData.chunks = [];
      }
      
      return parsedData;
    } catch (error) {
      console.error('JSON 解析失败:', error);
      return null;
    }
  };

  const handleInsert = async () => {
    try {
      props.onSwitchButtonState?.(true); // 开始提交

      let dataToSubmit: KnowledgeGraphData;
      
      if (inputMode === 'json') {
        const validatedData = validateKGData(jsonData);
        if (!validatedData) {
          throw new Error('JSON格式无效');
        }
        dataToSubmit = validatedData;
      } else { 
        // 验证表单数据
        if (!formData.entity_name || !formData.entity_type || !formData.description || !formData.source_id) {
          const missingFields = [];
          if (!formData.entity_name) missingFields.push('实体名称');
          if (!formData.entity_type) missingFields.push('实体类型');
          if (!formData.description) missingFields.push('实体描述');
          if (!formData.source_id) missingFields.push('来源ID');
          throw new Error(`以下字段不能为空：${missingFields.join('、')}`);
        }
        
        // 构造完整的知识图谱数据结构
        dataToSubmit = {
          entities: [formData],
          relationships: [],  // 空数组
          chunks: []         // 空数组
        };
      }

      // 调用API
      const response = await fetch(getApiUrl('/insert-custom-kg', 'knowledge'), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(dataToSubmit)
      });

      const data = await response.json();
      
      if (response.ok) {
        toast.success(
          (t) => (
            <div className={styles.toast}>
              {data.message || '插入成功'}
            </div>
          ),
          {
            duration: 2000,
            style: {
              borderRadius: "24px",
              background: "var(--md-sys-color-tertiary-container, #333)",
              color: "var(--text-color)",
            },
          }
        );
        
        // 成功后清空表单
        if (inputMode === 'form') {
          clearFormData();
        } else {
          setJsonData('');
        }
      } else {
        throw new Error(data.error || '未知错误');
      }
    } catch (error) {
      toast.error(
        (t) => (
          <div className={styles.toast}>
            {error instanceof Error ? error.message : '未知错误'}
          </div>
        ),
        {
          duration: 3000,
          style: {
            borderRadius: "24px",
            background: "var(--md-sys-color-error-container, #ffcdd2)",
            color: "var(--md-sys-color-on-error-container, #400)",
          },
        }
      );
    } finally {
      props.onSwitchButtonState?.(false); // 结束提交
      props.onValidityChange?.(false);
    }
  };

  return (
    <>
      <div className={styles["input-container"]}>
        {inputMode === 'json' ? (
          <textarea
            className={styles["json-input"]}
            placeholder="请输入JSON格式的实体数据,entities项不能为空。"
            value={jsonData}
            onChange={handleJsonChange}
          />
        ) : (
          <div className={styles["form-input"]}>
            <div className={styles["input-field"]}>
              <label>实体名称</label>
              <input
                id="entity_name"
                type="text"
                name="entity_name"
                value={formData.entity_name}
                onChange={handleFormChange}
                placeholder="请输入实体名称"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>实体类型</label>
              <input
                id="entity_type"
                type="text"
                name="entity_type"
                value={formData.entity_type}
                onChange={handleFormChange}
                placeholder="请输入实体类型"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>实体描述</label>
              <input
                id="description"
                name="description"
                value={formData.description}
                onChange={handleFormChange}
                placeholder="请输入实体描述"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>来源ID</label>
              <input
                id="source_id"
                type="text"
                name="source_id"
                value={formData.source_id}
                onChange={handleFormChange}
                placeholder="请输入来源ID"
              />
            </div>
          </div>
        )}
      </div>
      <div className={styles["button-container"]}>
        <div className={styles["spacer"]}></div>
        
        <div className={styles["input-switcher"]}>
          <button
            className={`${styles["switch-button"]} ${inputMode === 'form' ? styles.active : ''}`}
            onClick={() => handleModeSwitch('form')}
          >
            表单填写
          </button>
          <button
            className={`${styles["switch-button"]} ${inputMode === 'json' ? styles.active : ''}`}
            onClick={() => handleModeSwitch('json')}
          >
            JSON输入
          </button>
        </div>
        
        <div className={styles["example-button-container"]} style={{ visibility: inputMode === 'json' ? 'visible' : 'hidden' }}>
          <button
            className={styles["example-button"]}
            onClick={openJsonExample}
            style={{ display: inputMode === 'json' ? 'block' : 'none' }}
          >
            JSON示例
          </button>
        </div>
      </div>
      
      <AnimatePresence>
        {jsonExampleVisible && (
          <ModalComponent
            isOpen={jsonExampleVisible}
            style={jsonExampleCustomStyles}
            onRequestClose={closeJsonExample}
            appElement={document.getElementById("root")!}
          >
            <motion.div
              className={styles["json-example-modal"]}
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              transition={{ type: "spring", stiffness: 300, damping: 30 }}
            >
              <h3 className={styles["json-example-title"]}>JSON数据结构示例</h3>
              <pre className={styles["json-example-content"]}>
                {jsonExample}
              </pre>
              <div className={styles["json-example-actions"]}>
                <button
                  className={styles["close-example-button"]}
                  onClick={closeJsonExample}
                >
                  关闭
                </button>
              </div>
            </motion.div>
          </ModalComponent>
        )}
      </AnimatePresence>
      
      <Toaster position="top-center" />
    </>
  );
});
