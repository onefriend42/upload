"use client";

import { AvatarAnimater } from "@/app/lib/client/services/AvatarAnimater";//动画器
import { ThreeEnvironment } from "@/app/lib/client/services/ThreeEnvironment";//环境
import { useExpressionState } from "@/app/lib/client/states/states";//状态
import { VRMLoaderPlugin, VRMUtils } from "@pixiv/three-vrm";//vrm模型
import { useEffect, useRef, useState, startTransition } from "react";//状态管理
import { GLTFLoader } from "three/examples/jsm/Addons.js";//加载器
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";//FBX加载器
import { TextureLoader } from "three";//纹理加载器
import { useVRMAnimaterState } from "@/app/lib/client/states/states"//vrm move;
import { Box3, Vector3, AmbientLight, DirectionalLight, HemisphereLight, MeshStandardMaterial } from "three";//用于计算模型边界框和光照

interface VRMCanvasProps {
  debug: boolean;
  modelUrl?: string; // 模型URL路径
  modelType?: "vrm" | "fbx"; // 模型类型
}

export default function VRMCanvas({ debug, modelUrl, modelType = "vrm" }: VRMCanvasProps) {
  
  const containerRef = useRef<HTMLDivElement>(null);
  const [animater, setAnimater] = useState<AvatarAnimater>();
  const fbxAnimationFrameRef = useRef<number | null>(null);
  const isUnmountingRef = useRef(false); // 添加卸载标志
  const isMountedRef = useRef(true); // 添加挂载标志ref
  // ✏️ 新增状态管理
  const [animater1, setAnimater1] = useVRMAnimaterState((state) => [
    state.move_animater,
    state.setAnimater,
  ]);
  const [setGlobalAnimater] = useVRMAnimaterState((state) => [
    state.setAnimater,
  ]);
  const [expressions] = useExpressionState((state) => [
    state.expressionScores,
    state.setExpressionScores,

  ]);

  useEffect(() => {
    // 检查是否正在卸载
    if (isUnmountingRef.current || !isMountedRef.current) return;
    
    // 添加安全检查，确保animater存在且有updateExpression方法
    if (animater && typeof animater.updateExpression === 'function') {
      try {
        // 使用 startTransition 包装，避免与 Suspense 冲突
        startTransition(() => {
          if (isMountedRef.current && !isUnmountingRef.current && animater) {
            console.log("即将调用 updateExpression 的 animater 对象:", animater);
            animater.updateExpression(expressions);
            console.log("expressions", expressions);
          }
        });
      } catch (error) {
        console.error("更新表情失败:", error);
      }
    }
  }, [expressions, animater]); // 添加animater到依赖项

  useEffect(() => {
    // 重置卸载标志（组件重新挂载时）
    isUnmountingRef.current = false;
    isMountedRef.current = true;
    
    if (!containerRef.current) return;
    
    // 确定实际模型类型和URL
    const actualModelType = modelType || (modelUrl?.endsWith('.fbx') ? 'fbx' : 'vrm');
    
    // 如果modelType是fbx但没有modelUrl，等待URL设置
    if (actualModelType === 'fbx' && !modelUrl) {
      console.log("⏸️ 等待FBX模型URL...");
      return;
    }
    
    // 如果modelType是vrm但没有modelUrl，使用默认VRM
    const defaultModelUrl = modelUrl || (actualModelType === 'vrm' ? "/models/avatar13.vrm" : undefined);
    
    if (!defaultModelUrl) {
      console.log("⏸️ 等待模型URL...");
      return;
    }
    
    if (actualModelType === 'vrm' && !modelUrl) {
      console.log("🎭 使用默认VRM模型:", defaultModelUrl);
    }

    // 添加挂载标志，用于检查组件是否仍然挂载
    let isMounted = true;
    let fbxLoaderInstance: FBXLoader | null = null;
    let gltfLoaderInstance: GLTFLoader | null = null;
    let environmentInstance: ThreeEnvironment | null = null;

    const environment = new ThreeEnvironment(
      containerRef.current?.clientWidth,
      containerRef.current?.clientHeight,
      debug
    );
    environmentInstance = environment;
    const { renderer, scene, camera, clock, orbitControls } =
      environment.getEssentials();
    containerRef.current.appendChild(renderer.domElement);

    if (actualModelType === 'fbx') {
      // 加载 FBX 模型
      console.log("🎨 加载FBX模型:", defaultModelUrl);
      fbxLoaderInstance = new FBXLoader();
      
      // 不要使用setPath，因为defaultModelUrl已经是完整路径
      // 如果使用setPath，会导致路径重复（例如：/models_fbx/models_fbx/xxx.fbx）
      
      fbxLoaderInstance.load(
        defaultModelUrl,
        (fbx) => {
          // 检查组件是否仍然挂载（使用ref确保获取最新值）
          if (!isMounted || !isMountedRef.current || !containerRef.current || isUnmountingRef.current) {
            console.warn("⚠️ 组件已卸载，取消FBX模型加载");
            return;
          }
          console.log("✅ FBX模型加载成功");
          
          // 获取FBX文件名（不含扩展名）以查找对应的.fbm文件夹
          const fbxFileName = defaultModelUrl.split('/').pop()?.replace('.fbx', '') || '';
          
          // .fbm文件夹名称可能与FBX文件名不完全匹配
          // 例如：FBX: MEN-xxx_20251109_080127_textured.fbx
          // .fbm: input_20251109_080127_MEN-xxx_UVtextures_textured.fbm
          // 所以我们需要通过API路由自动查找，或者尝试多个可能的名称
          
          console.log("🔍 FBX文件名:", fbxFileName);
          
          // 遍历所有子对象，加载纹理并调整材质属性
          fbx.traverse((child: any) => {
            if (child.isMesh) {
              child.castShadow = false; // 关闭阴影，更柔和
              child.receiveShadow = false;
              child.frustumCulled = false;
              
              // 调整材质属性，减少反光
              if (child.material) {
                const materials = Array.isArray(child.material) ? child.material : [child.material];
                materials.forEach((mat: any) => {
                  if (mat) {
                    // 调试：打印材质类型和属性
                    console.log("🔍 材质类型:", mat.type, "材质名称:", mat.name);
                    console.log("🔍 材质属性检查:", {
                      hasRoughness: mat.roughness !== undefined,
                      hasMetalness: mat.metalness !== undefined,
                      hasShininess: mat.shininess !== undefined,
                      roughness: mat.roughness,
                      metalness: mat.metalness,
                      shininess: mat.shininess
                    });
                    
                    // 标记材质是否已经转换过
                    let isConvertedMaterial = false;
                    
                    // 如果材质不是PBR材质，尝试转换为MeshStandardMaterial
                    if (mat.type !== 'MeshStandardMaterial' && mat.type !== 'MeshPhysicalMaterial') {
                      console.log("🔄 转换材质为PBR材质:", mat.type, "-> MeshStandardMaterial");
                      const newMat = new MeshStandardMaterial();
                      
                      // 复制原有属性
                      if (mat.map) newMat.map = mat.map;
                      if (mat.color) newMat.color.copy(mat.color);
                      if (mat.opacity !== undefined) newMat.opacity = mat.opacity;
                      if (mat.transparent !== undefined) newMat.transparent = mat.transparent;
                      if (mat.side !== undefined) newMat.side = mat.side;
                      
                      // 设置PBR属性（进一步增加粗糙度，降低金属度，减少反光）
                      newMat.roughness = 0.7; // 进一步增加粗糙度，大幅减少反光
                      newMat.metalness = 0.1; // 降低金属度
                      
                      // 替换材质
                      if (Array.isArray(child.material)) {
                        const index = child.material.indexOf(mat);
                        if (index !== -1) {
                          child.material[index] = newMat;
                        }
                      } else {
                        child.material = newMat;
                      }
                      
                      newMat.needsUpdate = true;
                      console.log("✅ 材质已转换为PBR材质，roughness:", newMat.roughness, "metalness:", newMat.metalness);
                      // 继续处理纹理加载等
                      mat = newMat; // 更新mat引用，以便后续代码使用新材质
                      isConvertedMaterial = true; // 标记为已转换的材质
                    }
                    
                    // 检查材质是否有纹理贴图但未加载
                    if (mat.map === null || mat.map === undefined) {
                      // 尝试加载纹理
                      const textureLoader = new TextureLoader();
                      
                      // 从FBX文件名推断纹理文件名
                      // 例如：FBX: MEN-Jackets_Vests-id_00003336-09_1_front_20251109_080127_textured.fbx
                      // 纹理：input_20251109_080127_MEN-Jackets_Vests-id_00003336-09_1_front_UVtextures.png
                      // .fbm: input_20251109_080127_MEN-Jackets_Vests-id_00003336-09_1_front_UVtextures_textured.fbm
                      
                      // 尝试匹配两种可能的命名格式
                      let textureFileName = '';
                      let fbmFolderName = '';
                      
                      // 格式1: MEN-xxx_20251109_080127_textured.fbx -> input_20251109_080127_MEN-xxx_UVtextures.png
                      const match1 = fbxFileName.match(/(.+?)_(\d{8}_\d{6})_textured$/);
                      if (match1) {
                        const baseName = match1[1];
                        const timestamp = match1[2];
                        textureFileName = `input_${timestamp}_${baseName}_UVtextures.png`;
                        fbmFolderName = `input_${timestamp}_${baseName}_UVtextures_textured.fbm`;
                      } else {
                        // 格式2: MEN-xxx_20251109_080127_UVtextures_textured.fbx -> input_20251109_080127_MEN-xxx_UVtextures.png
                        const match2 = fbxFileName.match(/(.+?)_(\d{8}_\d{6})_UVtextures_textured$/);
                        if (match2) {
                          const baseName = match2[1];
                          const timestamp = match2[2];
                          textureFileName = `input_${timestamp}_${baseName}_UVtextures.png`;
                          fbmFolderName = `${fbxFileName}.fbm`;
                        }
                      }
                      
                      if (textureFileName && fbmFolderName) {
                        // 优先尝试通过API路由加载（更可靠，会自动查找匹配的.fbm文件夹）
                        const apiTexturePath = `/api/models_fbx/${fbmFolderName}/${textureFileName}`;
                        console.log("🎨 尝试通过API加载纹理:", apiTexturePath);
                        
                        textureLoader.load(
                          apiTexturePath,
                          (texture) => {
                            console.log("✅ 纹理加载成功:", apiTexturePath);
                            mat.map = texture;
                            // 通过调整材质颜色来增强纹理的饱和度
                            // 在PBR材质中，color会与纹理相乘，所以增加color的饱和度可以增强最终显示
                            if (mat.color) {
                              const hsl = { h: 0, s: 0, l: 0 };
                              mat.color.getHSL(hsl);
                              hsl.s = Math.min(1.0, hsl.s * 1.6); // 增加60%的饱和度
                              hsl.l = Math.min(1.0, hsl.l * 1.15); // 增加15%的亮度
                              mat.color.setHSL(hsl.h, hsl.s, hsl.l);
                              console.log("🎨 纹理加载后增强颜色饱和度:", mat.color, "HSL:", hsl);
                            }
                            mat.needsUpdate = true;
                          },
                          undefined,
                          (error) => {
                            console.warn("⚠️ 通过API加载纹理失败:", apiTexturePath, error);
                            // 如果API路径失败，尝试直接使用纹理文件名（API路由会自动查找）
                            const fallbackPath = `/api/models_fbx/${textureFileName}`;
                            console.log("🔄 尝试备用路径:", fallbackPath);
                            textureLoader.load(
                              fallbackPath,
                              (texture) => {
                                console.log("✅ 备用路径加载成功:", fallbackPath);
                                mat.map = texture;
                                // 通过调整材质颜色来增强纹理的饱和度
                                if (mat.color) {
                                  const hsl = { h: 0, s: 0, l: 0 };
                                  mat.color.getHSL(hsl);
                                  hsl.s = Math.min(1.0, hsl.s * 1.6); // 增加60%的饱和度
                                  hsl.l = Math.min(1.0, hsl.l * 1.15); // 增加15%的亮度
                                  mat.color.setHSL(hsl.h, hsl.s, hsl.l);
                                  console.log("🎨 纹理加载后增强颜色饱和度:", mat.color, "HSL:", hsl);
                                }
                                mat.needsUpdate = true;
                              },
                              undefined,
                              () => {
                                console.warn("⚠️ 无法找到纹理文件，模型将显示为白模");
                              }
                            );
                          }
                        );
                      } else {
                        // 如果无法匹配文件名，通过API路由自动查找（API会搜索所有.fbm文件夹）
                        console.log("⚠️ 无法从FBX文件名推断纹理文件名，通过API自动查找");
                        // 尝试查找任何包含PNG的.fbm文件夹
                        const fallbackApiPath = `/api/models_fbx/${fbxFileName.replace('_textured', '')}_UVtextures.png`;
                        textureLoader.load(
                          fallbackApiPath,
                          (texture) => {
                            console.log("✅ 找到备用纹理:", fallbackApiPath);
                            mat.map = texture;
                            // 通过调整材质颜色来增强纹理的饱和度
                            if (mat.color) {
                              const hsl = { h: 0, s: 0, l: 0 };
                              mat.color.getHSL(hsl);
                              hsl.s = Math.min(1.0, hsl.s * 1.6); // 增加60%的饱和度
                              hsl.l = Math.min(1.0, hsl.l * 1.15); // 增加15%的亮度
                              mat.color.setHSL(hsl.h, hsl.s, hsl.l);
                              console.log("🎨 纹理加载后增强颜色饱和度:", mat.color, "HSL:", hsl);
                            }
                            mat.needsUpdate = true;
                          },
                          undefined,
                          () => {
                            console.warn("⚠️ 无法找到纹理文件，模型将显示为白模");
                          }
                        );
                      }
                    } else {
                      console.log("✅ 材质已有纹理贴图:", mat.map);
                      // 如果材质已经有纹理，也需要增强颜色饱和度
                      if (mat.color) {
                        const oldColor = mat.color.clone();
                        const hsl = { h: 0, s: 0, l: 0 };
                        mat.color.getHSL(hsl);
                        hsl.s = Math.min(1.0, hsl.s * 1.6); // 增加60%的饱和度
                        hsl.l = Math.min(1.0, hsl.l * 1.15); // 增加15%的亮度
                        mat.color.setHSL(hsl.h, hsl.s, hsl.l);
                        console.log("🎨 已有纹理材质增强颜色饱和度:", oldColor, "->", mat.color, "HSL:", hsl);
                      }
                    }
                    
                    // 调整光泽度/反光度（降低光泽度）
                    if (mat.shininess !== undefined) {
                      const oldShininess = mat.shininess;
                      mat.shininess = Math.max(10, mat.shininess * 0.3); // 降低shininess
                      console.log("🔧 调整shininess:", oldShininess, "->", mat.shininess);
                    }
                    // 调整粗糙度（如果使用PBR材质）- 只对未转换的材质进行调整
                    if (mat.roughness !== undefined && !isConvertedMaterial) {
                      const oldRoughness = mat.roughness;
                      mat.roughness = Math.min(0.9, (mat.roughness || 0.5) + 0.3); // 增加粗糙度，减少反光
                      console.log("🔧 调整roughness:", oldRoughness, "->", mat.roughness);
                    } else if (isConvertedMaterial) {
                      // 对于已转换的材质，进一步增加粗糙度以减少反光
                      const oldRoughness = mat.roughness;
                      mat.roughness = Math.min(0.95, mat.roughness + 0.2); // 进一步增加粗糙度
                      console.log("🔧 进一步调整已转换材质的roughness:", oldRoughness, "->", mat.roughness);
                    }
                    // 降低金属度（如果使用PBR材质）- 只对未转换的材质进行调整
                    if (mat.metalness !== undefined && !isConvertedMaterial) {
                      const oldMetalness = mat.metalness;
                      mat.metalness = Math.max(0, (mat.metalness || 0.5) - 0.3); // 降低金属度
                      console.log("🔧 调整metalness:", oldMetalness, "->", mat.metalness);
                    } else if (isConvertedMaterial) {
                      console.log("⏭️ 跳过metalness调整（已转换材质，使用转换时的值）:", mat.metalness);
                    }
                    // 进一步降低反射强度（减少反光）
                    if (mat.specular !== undefined) {
                      if (mat.specular.r !== undefined) {
                        // 如果是Color类型
                        mat.specular.multiplyScalar(0.15); // 进一步降低反射
                      } else {
                        // 如果是数值类型
                        mat.specular = mat.specular * 0.15; // 进一步降低反射
                      }
                    }
                    // 降低环境光反射
                    if (mat.emissive !== undefined) {
                      mat.emissive.multiplyScalar(0.1); // 降低自发光
                    }
                    
                    // 增加颜色饱和度（提升鲜艳度）- 只对没有纹理的材质进行调整
                    // 有纹理的材质已经在加载纹理时调整过了
                    if (mat.color && !mat.map) {
                      const oldColor = mat.color.clone();
                      // 将RGB转换为HSL，增加饱和度，再转回RGB
                      const hsl = { h: 0, s: 0, l: 0 };
                      mat.color.getHSL(hsl);
                      // 增加饱和度（s值），但不超过1.0
                      hsl.s = Math.min(1.0, hsl.s * 1.6); // 增加60%的饱和度
                      // 稍微增加亮度（l值），让颜色更鲜艳
                      hsl.l = Math.min(1.0, hsl.l * 1.15); // 增加15%的亮度
                      mat.color.setHSL(hsl.h, hsl.s, hsl.l);
                      console.log("🎨 增加无纹理材质的颜色饱和度:", oldColor, "->", mat.color, "HSL:", hsl);
                    }
                    
                    mat.needsUpdate = true;
                  }
                });
              }
            }
          });
          
          // 计算模型的边界框，用于调整相机位置
          const box = new Box3().setFromObject(fbx);
          const center = new Vector3();
          const size = new Vector3();
          box.getCenter(center);
          box.getSize(size);
          
          console.log("📐 FBX模型尺寸:", size);
          console.log("📍 FBX模型中心:", center);
          
          // 检查边界框是否有效
          const maxDim = Math.max(size.x, size.y, size.z);
          if (maxDim > 0.001) {
            // 将模型底部对齐到原点（y=0），而不是中心对齐
            // 这样模型会站在地面上，而不是悬浮
            const bottomY = box.min.y;
            fbx.position.set(-center.x, -bottomY, -center.z);
            
            console.log("📏 模型边界框:", {
              min: box.min,
              max: box.max,
              center: center,
              size: size,
              bottomY: bottomY
            });
            
            // 根据模型大小调整缩放（如果模型太大或太小）
            let scale = 1;
            if (maxDim > 10) {
              // 模型太大，需要缩小
              scale = 1 / maxDim;
              console.log("🔽 模型太大，缩放为:", scale);
            } else if (maxDim < 0.1) {
              // 模型太小，需要放大
              scale = 1 / maxDim;
              console.log("🔼 模型太小，缩放为:", scale);
            }
            if (scale !== 1) {
              fbx.scale.setScalar(scale);
              // 缩放后需要重新计算位置
              const scaledBottomY = bottomY * scale;
              fbx.position.y = -scaledBottomY;
            }
            
            // 计算缩放后的实际尺寸
            const scaledSize = new Vector3(size.x * scale, size.y * scale, size.z * scale);
            const modelHeight = scaledSize.y;
            const modelCenterY = modelHeight / 2; // 模型中心高度（因为底部在y=0）
            
            // 调整相机位置以查看完整模型
            // 相机距离根据模型的最大尺寸计算，确保能看到完整模型
            const distance = Math.max(scaledSize.x, scaledSize.y, scaledSize.z) * 3;
            // 相机高度设置为模型中心高度，稍微高一点以便看到完整模型
            camera.position.set(0, modelCenterY * 1.1, distance);
            // 看向模型中心
            camera.lookAt(0, modelCenterY, 0);
            
            // 更新orbitControls，目标点在模型中心
            orbitControls.target.set(0, modelCenterY, 0);
            
            console.log("📐 缩放后模型尺寸:", scaledSize);
            console.log("📏 模型中心高度:", modelCenterY);
          } else {
            // 边界框无效，使用默认设置
            console.warn("⚠️ 无法计算模型边界框，使用默认相机位置");
            fbx.position.set(0, 0, 0);
            camera.position.set(0, 1.5, 5);
            camera.lookAt(0, 0.75, 0);
            orbitControls.target.set(0, 0.75, 0);
          }
          orbitControls.update();
          
          // 清除ThreeEnvironment添加的默认光照
          const lightsToRemove: any[] = [];
          scene.traverse((child: any) => {
            if (child.isLight) {
              lightsToRemove.push(child);
            }
          });
          lightsToRemove.forEach(light => scene.remove(light));
          
          // 为FBX模型添加更自然、更有立体感的光照（增强强度）
          // 1. 环境光：适度增强，保持对比度
          const ambientLight = new AmbientLight(0xffffff, 0.6);
          scene.add(ambientLight);
          
          // 2. 半球光：模拟天空和地面的自然光照（增强强度）
          const hemisphereLight = new HemisphereLight(0xffffff, 0x444444, 0.8);
          hemisphereLight.position.set(0, 1, 0);
          scene.add(hemisphereLight);
          
          // 3. 主光源：增强强度，从右上方照射，产生明显的明暗对比
          const mainLight = new DirectionalLight(0xffffff, 1.5);
          mainLight.position.set(3, 4, 2); // 不normalize，保持距离感
          mainLight.castShadow = false;
          scene.add(mainLight);
          
          // 4. 补光：从左侧补充，减少阴影过暗（增强强度）
          const fillLight = new DirectionalLight(0xffffff, 0.8);
          fillLight.position.set(-2, 2, 1);
          fillLight.castShadow = false;
          scene.add(fillLight);
          
          // 5. 轮廓光：从后方照射，增强轮廓（增强强度）
          const rimLight = new DirectionalLight(0xffffff, 0.5);
          rimLight.position.set(0, 1, -4);
          rimLight.castShadow = false;
          scene.add(rimLight);
          
          console.log("💡 已为FBX模型添加自然光照（增强立体感）");
          
          scene.add(fbx);
          
          console.log("📷 相机位置:", camera.position);
          console.log("🎯 相机目标:", orbitControls.target);
          
          // FBX模型渲染循环，需要更新orbitControls
          const renderLoop = () => {
            // 检查组件是否仍然挂载（使用ref确保获取最新值）
            if (!isMounted || !isMountedRef.current || !containerRef.current || isUnmountingRef.current) {
              if (fbxAnimationFrameRef.current !== null) {
                try {
                  cancelAnimationFrame(fbxAnimationFrameRef.current);
                } catch (e) {
                  console.warn("取消动画帧时出错:", e);
                }
                fbxAnimationFrameRef.current = null;
              }
              return;
            }
            
            try {
              // 更新窗口大小
              const width = containerRef.current.clientWidth;
              const height = containerRef.current.clientHeight;
              if (renderer && renderer.domElement && (renderer.domElement.width !== width || renderer.domElement.height !== height)) {
                renderer.setSize(width, height, false);
                if (camera) {
                  camera.aspect = width / height;
                  camera.updateProjectionMatrix();
                }
              }
              
              // 更新控制器
              if (orbitControls && typeof orbitControls.update === 'function') {
                orbitControls.update();
              }
              
              // 渲染场景
              if (renderer && scene && camera) {
                renderer.render(scene, camera);
              }
              
              // 继续渲染循环（使用ref确保获取最新值）
              if (isMounted && isMountedRef.current && !isUnmountingRef.current && containerRef.current) {
                fbxAnimationFrameRef.current = requestAnimationFrame(renderLoop);
              }
            } catch (error) {
              console.error("渲染循环出错:", error);
              // 出错时停止循环
              if (fbxAnimationFrameRef.current !== null) {
                try {
                  cancelAnimationFrame(fbxAnimationFrameRef.current);
                } catch (e) {
                  // 忽略
                }
                fbxAnimationFrameRef.current = null;
              }
            }
          };
          renderLoop();
          
          console.log("✅ FBX模型渲染已启动");
        },
        (progress) => {
          console.log("📊 FBX加载进度:", (progress.loaded / progress.total * 100) + "%");
        },
        (error) => {
          console.error("❌ FBX模型加载失败:", error);
        }
      );
    } else {
      // 加载 VRM 模型
      console.log("🎭 加载VRM模型:", defaultModelUrl);
      gltfLoaderInstance = new GLTFLoader();
      gltfLoaderInstance.register((parser) => {
        return new VRMLoaderPlugin(parser);
      });
      gltfLoaderInstance.load(defaultModelUrl, (gltf) => {
        // 检查组件是否仍然挂载（使用ref确保获取最新值）
        if (!isMounted || !isMountedRef.current || !containerRef.current || isUnmountingRef.current) {
          console.warn("⚠️ 组件已卸载，取消VRM模型加载");
          return;
        }
        console.log("✅ VRM模型加载成功");
        const vrm = gltf.userData.vrm;
        const vrmScene = vrm.scene;
        VRMUtils.removeUnnecessaryJoints(gltf.scene);
        VRMUtils.removeUnnecessaryVertices(gltf.scene);

        vrmScene.traverse((obj: any) => {
          obj.frustumCulled = false;
        });

        scene.add(vrmScene);

        // 为VRM模型恢复原来的明亮光照（移除柔和光照，添加更亮的光照）
        // 清除ThreeEnvironment添加的柔和光照
        const lightsToRemove: any[] = [];
        scene.traverse((child: any) => {
          if (child.isLight) {
            lightsToRemove.push(child);
          }
        });
        lightsToRemove.forEach(light => scene.remove(light));
        
        // 添加VRM模型专用的明亮光照
        const vrmAmbientLight = new AmbientLight(0xffffff, 1.0); // 更亮的环境光
        scene.add(vrmAmbientLight);
        
        const vrmMainLight = new DirectionalLight(0xffffff, 1.2); // 更亮的主光源
        vrmMainLight.position.set(1, 1, 1).normalize();
        scene.add(vrmMainLight);
        
        const vrmFillLight = new DirectionalLight(0xffffff, 0.6); // 补光
        vrmFillLight.position.set(-1, 0.5, 0.5).normalize();
        scene.add(vrmFillLight);
        
        console.log("💡 已为VRM模型添加明亮光照");

        // 恢复VRM模型的原始相机位置和视角
        camera.position.set(0, 1.5, -1);
        camera.lookAt(new Vector3(0, 0, 1));
        orbitControls.target.set(0, 1.5, 1.0);
        orbitControls.update();
        
        console.log("📷 VRM相机位置已恢复:", camera.position);
        console.log("🎯 VRM相机目标:", orbitControls.target);

        const _animater = new AvatarAnimater(
          camera,
          renderer,
          vrm,
          clock,
          orbitControls,
          scene
        );

        // 检查是否仍然挂载（使用ref确保获取最新值）
        if (!isMounted || !isMountedRef.current || !containerRef.current) {
          console.warn("⚠️ 组件已卸载，取消VRM动画器设置");
          return;
        }
        
        try {
          // 再次检查挂载状态，确保状态更新安全
          if (isMountedRef.current && !isUnmountingRef.current) {
            // 使用 startTransition 包装状态更新，避免与 Suspense 冲突
            startTransition(() => {
              // 双重检查，确保在回调执行时组件仍然挂载
              if (isMountedRef.current && !isUnmountingRef.current && containerRef.current) {
                try {
                  setAnimater(_animater);
                  // 检查 setGlobalAnimater 是否存在且是函数
                  if (setGlobalAnimater && typeof setGlobalAnimater === 'function') {
                    setGlobalAnimater(_animater);
                  }
                } catch (stateError) {
                  console.warn("状态更新失败（组件可能已卸载）:", stateError);
                }
              }
            });
          }

          if (isMounted && isMountedRef.current && containerRef.current) {
            _animater.updateVrm();
            _animater.initializeActionPlayer();
            environment.render(containerRef.current, _animater);
          }
        } catch (error) {
          console.error("设置VRM动画器失败:", error);
        }
      });
    }

    // 清理函数
    return () => {
      // 标记组件正在卸载（先设置ref，再设置局部变量）
      isMountedRef.current = false;
      isUnmountingRef.current = true;
      isMounted = false;
      
      // 取消FBX渲染循环
      if (fbxAnimationFrameRef.current !== null) {
        try {
          cancelAnimationFrame(fbxAnimationFrameRef.current);
        } catch (e) {
          console.warn("取消动画帧时出错:", e);
        }
        fbxAnimationFrameRef.current = null;
      }
      
      // 清理加载器（如果存在）
      if (fbxLoaderInstance) {
        fbxLoaderInstance = null;
      }
      if (gltfLoaderInstance) {
        gltfLoaderInstance = null;
      }
      
      // 清理DOM元素
      try {
        if (containerRef.current && environmentInstance) {
          try {
            const essentials = environmentInstance.getEssentials();
            if (essentials && essentials.renderer && essentials.renderer.domElement) {
              if (containerRef.current.contains(essentials.renderer.domElement)) {
                containerRef.current.removeChild(essentials.renderer.domElement);
              }
            }
          } catch (e) {
            // 忽略错误，可能元素已经被移除
            console.warn("清理DOM元素时出错:", e);
          }
        }
      } catch (e) {
        console.warn("清理DOM时出错:", e);
      }
      
      // 清理环境
      if (environmentInstance) {
        try {
          if (typeof environmentInstance.cleanUp === 'function') {
            environmentInstance.cleanUp();
          }
        } catch (e) {
          console.warn("清理环境时出错:", e);
        }
        environmentInstance = null;
      }
    };
  }, [modelUrl, modelType, debug]);

  return (
    <div ref={containerRef} style={{ width: "100%", height: "100%" }}></div>
  );
}
