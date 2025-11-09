"use client";

import { useState, forwardRef, useImperativeHandle } from 'react';
import styles from './DeleteEntity.module.css';
import toast, { Toaster } from "react-hot-toast";
import { getApiUrl } from "@/app/lib/config/api";

export const DeleteEntity = forwardRef((props: { 
  onValidityChange?: (isValid: boolean) => void;
  onSwitchButtonState?: (isUploading: boolean) => void;
}, ref) => {
  const [entityName, setEntityName] = useState('');
  const [formValid, setFormValid] = useState(false);

  // 验证实体名称是否不为空
  const validateEntityName = (name: string) => {
    const isValid = !!name && name.trim().length > 0;
    setFormValid(isValid);
    props.onValidityChange?.(isValid);
    return isValid;
  };

  // 暴露方法和状态给父组件
  useImperativeHandle(ref, () => ({
    handleDelete,
    clearEntityName,
    isValid: () => formValid,
    entityName: () => entityName
  }), [formValid, entityName]);

  const clearEntityName = () => {
    setEntityName('');
    validateEntityName('');
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    setEntityName(newValue);
    validateEntityName(newValue);
  };

  const handleDelete = async () => {
    try {
      props.onSwitchButtonState?.(true); // 开始提交
      
      if (!entityName.trim()) {
        throw new Error('请输入要删除的实体名称');
      }

      const response = await fetch(
        `${getApiUrl("/delete-entity", "knowledge")}/${encodeURIComponent(entityName.trim())}`,
        { method: 'DELETE' }
      );

      const data = await response.json();
      
      if (response.ok) {
        toast.success(
          (t) => (
            <div className={styles.toast}>
              {data.message || '删除成功'}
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
        
        // 成功后清空输入框
        clearEntityName();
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
      props.onValidityChange?.(validateEntityName(entityName));
    }
  };

  return (
    <>
      <div className={styles["input-container"]}>
        <div className={styles["input-field"]}>
          <label>实体名称</label>
          <input
            type="text"
            value={entityName}
            onChange={handleInputChange}
            placeholder="请输入要删除的实体名称"
            className={styles["entity-input"]}
          />
        </div>
      </div>
      <Toaster position="top-center" />
    </>
  );
});