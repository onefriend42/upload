"use client";
import React, { useState } from "react";
import FileUpload from "./FileUpload";
import Image from "next/image";
import styles from "./CharCreate.module.css";
import { useRouter } from "next/navigation";
import createCharacter from "@/app/lib/server/actions/create-character";

// 模拟类型和API，在实际项目中替换为真实导入
interface User {
  userId: string;
}

interface CharacterResponse {
  id: string;
  name: string;
}

enum MDEnhancements {
  CharacterRolePlaying = "CHARACTER_ROLE_PLAYING"
}

// API函数 - 调用真实的服务端操作
const createWithDb = async (formData: FormData): Promise<CharacterResponse> => {
  console.log("📤 [前端] 准备创建角色，FormData 内容:");
  console.log("   - name:", formData.get("name"));
  console.log("   - description:", formData.get("description"));
  console.log("   - referenceAudio:", formData.get("referenceAudio") ? "有" : "无");
  console.log("   - referenceText:", formData.get("referenceText"));
  
  try {
    // 调用服务端操作
    await createCharacter(formData);
    
    const avatarName = formData.get("name") as string;
    console.log("✅ [前端] 角色创建成功:", avatarName);
    
    return { id: "model-" + Date.now(), name: avatarName };
  } catch (error) {
    console.error("❌ [前端] 角色创建失败:", error);
    throw error;
  }
};

const createUserModelPrompt = async (data: { uid: string; model_id: string; enhancement: MDEnhancements }) => {
  console.log("创建提示词：", data);
  return { success: true };
};

// 模拟用户上下文
const useUser = (): User => {
  return { userId: "user-123" };
};

// 模拟toast组件
const toast = {
  success: (message: string) => console.log("成功：", message),
  error: (message: string) => console.log("错误：", message)
};

// 组件属性类型
type CharCreateProps = {
  onClose?: () => void;
};

// UI组件
const FormRow = ({ children }: { children: React.ReactNode }) => (
  <div style={{ marginBottom: "16px" }}>{children}</div>
);

const FormItem = ({ 
  label, 
  tip, 
  required, 
  children 
}: { 
  label: string; 
  tip?: string; 
  required?: boolean; 
  children: React.ReactNode 
}) => (
  <div>
    <label style={{ display: "block", marginBottom: "8px" }}>
      {label} {required && <span style={{ color: "red" }}>*</span>}
    </label>
    {tip && <p style={{ fontSize: "12px", color: "#666", marginBottom: "8px" }}>{tip}</p>}
    {children}
  </div>
);

const Button = ({ 
  type, 
  onClick, 
  variant, 
  loading, 
  children 
}: { 
  type?: "button" | "submit"; 
  onClick?: () => void; 
  variant?: "contained" | "outlined"; 
  loading?: boolean; 
  children: React.ReactNode 
}) => (
  <button
    type={type || "button"}
    onClick={onClick}
    disabled={loading}
    style={{ 
      padding: "8px 16px", 
      borderRadius: "4px",
      backgroundColor: variant === "contained" ? "#2196f3" : "transparent",
      color: variant === "contained" ? "white" : "#2196f3",
      border: variant === "contained" ? "none" : "1px solid #2196f3",
      cursor: loading ? "not-allowed" : "pointer",
      opacity: loading ? 0.7 : 1
    }}
  >
    {loading ? "处理中..." : children}
  </button>
);

// 模拟useMutation
const useMutation = <T extends unknown, R extends unknown>({ 
  mutationFn, 
  onSuccess, 
  onError 
}: { 
  mutationFn: () => Promise<R>; 
  onSuccess: (data: R) => void; 
  onError: (error: Error) => void; 
}) => {
  const [isPending, setIsPending] = useState(false);
  
  const mutate = async () => {
    setIsPending(true);
    try {
      const result = await mutationFn();
      onSuccess(result);
    } catch (err) {
      onError(err instanceof Error ? err : new Error(String(err)));
    } finally {
      setIsPending(false);
    }
  };
  
  return { mutate, isPending };
};

export default function CharCreate({ onClose }: CharCreateProps) {
  const { userId } = useUser();
  const router = useRouter();
  const [characterData, setCharacterData] = useState({
    name: "",
    description: "",
    model: "",
    referenceText: "",
  });
  const [characterImage, setCharacterImage] = useState<File | null>(null);
  const [referenceAudio, setReferenceAudio] = useState<File | null>(null);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setCharacterData({
      ...characterData,
      [name]: value,
    });
  };

  const handleImageUpload = (file: File) => {
    setCharacterImage(file);
  };

  const handleAudioUpload = (file: File) => {
    setReferenceAudio(file);
  };

  const createCharacterMutation = useMutation({
    mutationFn: async () => {
      if (!userId || !characterImage) {
        throw new Error("缺少必要信息");
      }

      // 创建角色表单数据
      const formData = new FormData();
      formData.append("name", characterData.name);
      formData.append("description", characterData.description);
      formData.append("userId", userId);
      formData.append("image", characterImage);
      formData.append("model", characterData.model || "gpt-4");
      
      // 添加参考音频和文本（如果提供）
      if (referenceAudio) {
        formData.append("referenceAudio", referenceAudio);
      }
      if (characterData.referenceText) {
        formData.append("referenceText", characterData.referenceText);
      }

      // 调用API创建角色
      const response = await createWithDb(formData);
      
      // 生成角色提示词
      if (response && response.id) {
        await createUserModelPrompt({
          uid: userId,
          model_id: response.id,
          enhancement: MDEnhancements.CharacterRolePlaying,
        });
      }
      
      return response;
    },
    onSuccess: () => {
      toast.success("角色创建成功！");
      router.refresh();
      onClose?.();
    },
    onError: (error: Error) => {
      toast.error(`创建失败: ${error.message}`);
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    // 验证表单
    if (!characterData.name.trim()) {
      toast.error("请输入角色名称");
      return;
    }
    
    if (!characterImage) {
      toast.error("请上传角色图片");
      return;
    }
    
    createCharacterMutation.mutate();
  };

  return (
    <div className={styles.container}>
      <form onSubmit={handleSubmit} className={styles.form}>
        <h2 className={styles.title}>创建新角色</h2>
        
        <FormRow>
          <FormItem
            label="角色名称"
            tip="输入一个独特的角色名称"
            required
          >
            <input
              type="text"
              name="name"
              value={characterData.name}
              onChange={handleInputChange}
              placeholder="输入角色名称"
              className={styles.input}
            />
          </FormItem>
        </FormRow>
        
        <FormRow>
          <FormItem
            label="角色描述"
            tip="详细描述角色特点和背景故事"
          >
            <textarea
              name="description"
              value={characterData.description}
              onChange={handleInputChange}
              placeholder="详细描述角色特点和背景故事"
              className={styles.textarea}
              rows={4}
            />
          </FormItem>
        </FormRow>
        
        <FormRow>
          <FormItem
            label="角色图片"
            tip="上传一张用于展示的角色图片"
            required
          >
            {characterImage ? (
              <div className={styles.imagePreview}>
                <Image
                  src={URL.createObjectURL(characterImage)}
                  alt="角色预览"
                  width={200}
                  height={200}
                  className={styles.previewImage}
                />
                <button
                  type="button"
                  onClick={() => setCharacterImage(null)}
                  className={styles.removeButton}
                >
                  重新选择
                </button>
              </div>
            ) : (
              <FileUpload type="image" passFile={handleImageUpload} />
            )}
          </FormItem>
        </FormRow>
        
        <FormRow>
          <FormItem
            label="参考音频（声音克隆）"
            tip="上传一段清晰的参考音频（3-10秒），用于克隆该角色的声音"
          >
            {referenceAudio ? (
              <div className={styles.audioPreview}>
                <p>已选择: {referenceAudio.name}</p>
                <button
                  type="button"
                  onClick={() => setReferenceAudio(null)}
                  className={styles.removeButton}
                >
                  重新选择
                </button>
              </div>
            ) : (
              <FileUpload type="audio" passFile={handleAudioUpload} />
            )}
          </FormItem>
        </FormRow>
        
        <FormRow>
          <FormItem
            label="参考文本"
            tip="输入参考音频对应的文本内容（用于声音训练）"
          >
            <input
              type="text"
              name="referenceText"
              value={characterData.referenceText}
              onChange={handleInputChange}
              placeholder="例如：你好，我是你的虚拟助手"
              className={styles.input}
            />
          </FormItem>
        </FormRow>
        
        <div className={styles.buttonGroup}>
          <Button
            type="button"
            onClick={onClose}
            variant="outlined"
          >
            取消
          </Button>
          <Button
            type="submit"
            variant="contained"
            loading={createCharacterMutation.isPending}
          >
            创建角色
          </Button>
        </div>
      </form>
    </div>
  );
} 