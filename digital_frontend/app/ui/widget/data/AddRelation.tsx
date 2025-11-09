"use client";

import { useState, forwardRef, useImperativeHandle, useEffect } from 'react';
import styles from './AddRelation.module.css';
import toast, { Toaster } from "react-hot-toast";
import { motion, AnimatePresence } from "framer-motion";
import ReactModal from "react-modal";
import { getApiUrl } from "@/app/lib/config/api";

// 添加类型断言，忽略类型错误
const ModalComponent = ReactModal as any;

interface RelationshipData {
  src_id: string;
  tgt_id: string;
  description: string;
  keywords: string;
  weight: number;
  source_id: string;
}

interface KnowledgeGraphData {
  entities: any[];
  relationships: RelationshipData[];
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

export const AddRelation = forwardRef((props: { 
  onValidityChange?: (isValid: boolean) => void;
  onSwitchButtonState?: (isUploading: boolean) => void;
}, ref) => {
  const [inputMode, setInputMode] = useState<'json' | 'form'>('form');
  const [jsonData, setJsonData] = useState('');
  const [formData, setFormData] = useState<RelationshipData>({
    src_id: '',
    tgt_id: '',
    description: '',
    keywords: '',
    weight: 1.0,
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
  const validateFormData = (data: RelationshipData) => {
    const isValid = Boolean(
      data.src_id.trim() && 
      data.tgt_id.trim() && 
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
    jsonData: () => jsonData,
    formData: () => formData
  }), [formValid, inputMode, jsonData, formData]);

  const clearFormData = () => {
    setFormData({
      src_id: '',
      tgt_id: '',
      description: '',
      keywords: '',
      weight: 1.0,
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
      [name]: name === 'weight' ? parseFloat(value) : value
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

      if (!Array.isArray(parsedData.relationships) || parsedData.relationships.length === 0) {
        console.error('关系数据格式无效: 关系数组为空或不存在');
        return null;
      }

      for (const relationship of parsedData.relationships) {
        if (!relationship.src_id || !relationship.tgt_id || !relationship.description || !relationship.source_id) {
          console.error('关系数据缺少必填字段:', relationship);
          return null;
        }
      }

      if (!Array.isArray(parsedData.entities)) {
        parsedData.entities = [];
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
        if (!formData.src_id || !formData.tgt_id || !formData.description || !formData.source_id || !formData.keywords || !formData.weight) {
          const missingFields = [];
          if (!formData.src_id) missingFields.push('起始实体ID');
          if (!formData.tgt_id) missingFields.push('目标实体ID');
          if (!formData.description) missingFields.push('关系描述');
          if (!formData.source_id) missingFields.push('来源ID');
          if (!formData.keywords) missingFields.push('关键词');
          if (!formData.weight) missingFields.push('权重');
          throw new Error(`以下字段不能为空：${missingFields.join('、')}`);
        }

        // 构造完整的知识图谱数据结构
        dataToSubmit = {
          entities: [], // 空数组，不创建新实体
          relationships: [{
            ...formData,
            src_id: formData.src_id.trim(),
            tgt_id: formData.tgt_id.trim()
          }],
          chunks: [] // 空数组
        };
      }

      // 调用API
      const response = await fetch(getApiUrl('/insert-custom', 'knowledge'), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(dataToSubmit)
      });

      const data = await response.json();
      console.log(data);
      
      if (response.ok) {
        toast.success(
          (t) => (
            <div className={styles.toast}>
              {data.message || '关系添加成功'}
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
        let errorMessage = data.error || '未知错误';
        if (errorMessage.includes('未在图谱中')) {
          errorMessage = '请先添加相关实体后再创建关系';
        }
        throw new Error(errorMessage);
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
            placeholder="请输入JSON格式的关系数据，relationships项不能为空。"
            value={jsonData}
            onChange={handleJsonChange}
          />
        ) : (
          <div className={styles["form-input"]}>
            <div className={styles["input-field"]}>
              <label>起始实体ID</label>
              <input
                type="text"
                name="src_id"
                value={formData.src_id}
                onChange={handleFormChange}
                placeholder="请输入起始实体ID"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>目标实体ID</label>
              <input
                type="text"
                name="tgt_id"
                value={formData.tgt_id}
                onChange={handleFormChange}
                placeholder="请输入目标实体ID"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>关系描述</label>
              <input
                name="description"
                value={formData.description}
                onChange={handleFormChange}
                placeholder="请输入关系描述"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>关键词</label>
              <input
                type="text"
                name="keywords"
                value={formData.keywords}
                onChange={handleFormChange}
                placeholder="请输入关键词，用逗号分隔"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>权重</label>
              <input
                type="number"
                name="weight"
                value={formData.weight}
                onChange={handleFormChange}
                min="0"
                max="1"
                step="0.1"
              />
            </div>
            <div className={styles["input-field"]}>
              <label>来源ID</label>
              <input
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