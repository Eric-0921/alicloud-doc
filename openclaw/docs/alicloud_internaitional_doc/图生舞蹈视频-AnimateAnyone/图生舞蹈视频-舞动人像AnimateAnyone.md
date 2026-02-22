舞动人像AnimateAnyone可基于人物图片和人物动作模板，生成人物动作视频。其中，包含3个独立的模型“舞动人像AnimateAnyone-detect”、“舞动人像AnimateAnyone-template”和“舞动人像AnimateAnyone”，分别提供人物图片合规检测、人物动作模板生成与人物视频生成能力。

**重要**

本文档仅适用于“中国内地（北京）”地域。如需使用模型，需使用“中国内地（北京）”地域的[API Key](https://bailian.console.alibabacloud.com/?tab=model#/api-key)。

### **模型概览**

#### **模型简介**

-   舞动人像AnimateAnyone-detect，是一个图像检测模型，用于检测输入的图片是否满足AnimateAnyone模型所需的人物图片规范。
    
-   舞动人像AnimateAnyone-template，是一个动作模板生成模型，用于从人物运动视频中提取人物动作并生成满足AnimateAnyone模型所需的动作模板。
    
-   舞动人像AnimateAnyone，是一个人物视频生成模型，可基于人物图片和动作模板生成人物动作视频。
    

#### **模型效果示例**

| **输入：人物图片** | **输入：动作视频** | **输出（按图片背景生成）** | **输出（按视频背景生成）** |
| --- | --- | --- | --- |
| ![05-9_16](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5770383371/p885845.png) |     |     |     |
| ![04-9_16](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9239161571/p885846.png) |     |     |     |

**说明**

-   以上示例，由集成了“舞动人像AnimateAnyone”的千问APP生成。
    
-   舞动人像AnimateAnyone模型的生成内容为视频画面，不包含音频。
    

### **资费与限流**

| **模式** | **模型名称** | **单价** | **任务下发接口QPS限制** | **同时处理中任务数量** |
| --- | --- | --- | --- | --- |
| 模型调用 | animate-anyone-detect-gen2 | 模型调用，后付费： $0.000574/张 | 5   | 同步接口无限制 |
| animate-anyone-template-gen2 | 模型调用，后付费： $0.011469/秒 | 1 （在同一时刻，只有1个作业实际处于运行状态，其他队列中的作业处于排队状态） |
| animate-anyone-gen2 |

### 前提条件

已开通服务并获得API-KEY：[获取API Key](/help/zh/model-studio/get-api-key)。

### 模型调用

-   舞动人像AnimateAnyone系列模型支持后付费调用。
    
-   调用时，需按模型名称调用对应模型，并请参照以下调用顺序：
    
    a. 调用“舞动人像AnimateAnyone-detect”模型确认输入的人物图像符合规范（可参考文档：[AnimateAnyone 图像检测](/help/zh/model-studio/animate-anyone-detect-api)）；
    
    b. 调用“舞动人像AnimateAnyone-template”模型输入人物运动视频以生成人物动作模板（可参考文档：[AnimateAnyone 动作模板生成](/help/zh/model-studio/animate-anyone-template-api)）。
    
    c. 调用“舞动人像AnimateAnyone”模型输入通过检测的人物图像和人物动作模板ID以生成视频（可参考文档：[AnimateAnyone 视频生成](/help/zh/model-studio/animateanyone-video-generation-api)）。