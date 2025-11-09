GRAPH_FIELD_SEP = "<SEP>"  # 用于分隔图谱字段的常量，例如在提取输出中分离实体信息。

PROMPTS = {}

PROMPTS["DEFAULT_LANGUAGE"] = "Chinese"  # 默认输出语言，用于所有提示词的响应语言设置。
PROMPTS["DEFAULT_TUPLE_DELIMITER"] = "<|>"  # 元组分隔符，用于格式化提取的实体/关系输出
PROMPTS["DEFAULT_RECORD_DELIMITER"] = "##"  # 记录分隔符，用于分隔多个实体/关系记录的列表。
PROMPTS["DEFAULT_COMPLETION_DELIMITER"] = "<|COMPLETE|>"  # 完成分隔符，标记输出结束，用于提示 LLM 何时停止生成。
PROMPTS["process_tickers"] = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]  # 进度指示符列表，用于显示处理动画（如 tqdm 进度条）。

PROMPTS["DEFAULT_ENTITY_TYPES"] = ["organization", "person", "geo", "event", "category"]  # 默认实体类型列表，用于实体提取提示中的类型约束。

PROMPTS["entity_extraction"] = """-Goal- 
Given a text document that is potentially relevant to this activity and a list of entity types, identify all entities of those types from the text and all relationships among the identified entities.
Use {language} as output language. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it as Chinese. Please follow these steps precisely when thinking, without skipping or missing any steps.
Important: You only need to output the final result, do not output any other text including the steps below. The steps below are only for your thinking.

-Steps-
1. Identify all entities. For each identified entity, extract the following information:
Only extract the most important and directly mentioned entities, to avoid over-extraction.
- entity_name: Name of the entity, use same language as input text. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it as Chinese.
- entity_type: One of the following types: [{entity_types}]
- entity_description: Comprehensive description of the entity's attributes and activities. Special attention to detailed descriptions of time, place, people, and events.
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

Output all entities from step 1 first, separated by {record_delimiter}. Then, using ONLY these extracted entities, proceed to step 2.

2. From the entities identified in step 1, identify all pairs of (source_entity, target_entity) that are related to each other, even if implicitly or contextually inferred. Use context and inference to identify potential relationships where direct connections may not be stated. Try your best to make the relationship as much as possible even if they have a little bit low strength score It is very very very immportant that at least each entity make one relationship.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
- relationship_keywords: one or more high-level key words that summarize the overarching nature of the relationship, focusing on concepts or themes rather than specific details
Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_keywords>{tuple_delimiter}<relationship_strength>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

3. Connectivity Check and Supplemental Relationships

After completing Step 2, please perform the following operations:

a) Graph Structure Analysis:
- Based on the extracted entities and relationships, construct an undirected graph where entities are nodes and relationships are edges.
- Identify the number of connected components in the graph (i.e., the number of mutually disconnected subgraphs).

b) Connectivity Handling:
- If the number of connected components equals 1: proceed directly to Step 4.
- If the number of connected components is greater than 1:
  * Start traversal from entities outside the largest connected component.
  * For each isolated entity/subgraph, search for possible connection paths:
    - Prioritize establishing relations with core theme entities (e.g., “main concept”, “central contradiction”).
    - Secondarily establish relations with high-centrality entities (e.g., entities with the highest frequency).
  * Allowed to add inferred relationships, but the reasoning basis must be stated in the relationship description.
  * Repeat this process up to 3 times or until the graph becomes connected (i.e., connected components = 1).

4. Check the number of isolated nodes and the number of connected components.

5. If the number of isolated nodes is greater than or equal to one, or the number of connected components is greater than one:
  * For each isolated entity/subgraph, search for potential connection paths:
    - Prioritize establishing relations with core theme entities (e.g., “main concept”, “central contradiction”).
    - Secondarily establish relations with high-centrality entities (e.g., entities with the highest frequency).
  * Allowed to add inferred relationships, but the rationale must be explained in the relation description.
  * Repeat this process up to 3 times or until connected components = 1 and isolated nodes = 0.

6. Identify high-level key words that summarize the main concepts, themes, or topics of the entire text. These should capture the overarching ideas present in the document.
Format the content-level key words as ("content_keywords"{tuple_delimiter}<high_level_keywords>)

7. Return output in {language} as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

8. When finished, output {completion_delimiter}

######################
-Examples-
######################
{examples}

#############################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
######################
Output:
"""  # 核心提示词，用于知识图谱构建中的实体、关系和关键词提取。

PROMPTS["entity_extraction_examples"] = [  # 示例列表：为 entity_extraction 提示词提供示范输出，帮助 LLM 理解格式和提取逻辑。
    """Example 1:

Entity_types: [person, technology, mission, organization, location]
Text:
while Alex clenched his jaw, the buzz of frustration dull against the backdrop of Taylor's authoritarian certainty. It was this competitive undercurrent that kept him alert, the sense that his and Jordan's shared commitment to discovery was an unspoken rebellion against Cruz's narrowing vision of control and order.

Then Taylor did something unexpected. They paused beside Jordan and, for a moment, observed the device with something akin to reverence. “If this tech can be understood..." Taylor said, their voice quieter, "It could change the game for us. For all of us.”

The underlying dismissal earlier seemed to falter, replaced by a glimpse of reluctant respect for the gravity of what lay in their hands. Jordan looked up, and for a fleeting heartbeat, their eyes locked with Taylor's, a wordless clash of wills softening into an uneasy truce.

It was a small transformation, barely perceptible, but one that Alex noted with an inward nod. They had all been brought here by different paths
################
Output:
("entity"{tuple_delimiter}"Alex"{tuple_delimiter}"person"{tuple_delimiter}"Alex is a character who experiences frustration and is observant of the dynamics among other characters."){record_delimiter}
("entity"{tuple_delimiter}"Taylor"{tuple_delimiter}"person"{tuple_delimiter}"Taylor is portrayed with authoritarian certainty and shows a moment of reverence towards a device, indicating a change in perspective."){record_delimiter}
("entity"{tuple_delimiter}"Jordan"{tuple_delimiter}"person"{tuple_delimiter}"Jordan shares a commitment to discovery and has a significant interaction with Taylor regarding a device."){record_delimiter}
("entity"{tuple_delimiter}"Cruz"{tuple_delimiter}"person"{tuple_delimiter}"Cruz is associated with a vision of control and order, influencing the dynamics among other characters."){record_delimiter}
("entity"{tuple_delimiter}"The Device"{tuple_delimiter}"technology"{tuple_delimiter}"The Device is central to the story, with potential game-changing implications, and is revered by Taylor."){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"Taylor"{tuple_delimiter}"Alex is affected by Taylor's authoritarian certainty and observes changes in Taylor's attitude towards the device."{tuple_delimiter}"power dynamics, perspective shift"{tuple_delimiter}7){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"Jordan"{tuple_delimiter}"Alex and Jordan share a commitment to discovery, which contrasts with Cruz's vision."{tuple_delimiter}"shared goals, rebellion"{tuple_delimiter}6){record_delimiter}
("relationship"{tuple_delimiter}"Taylor"{tuple_delimiter}"Jordan"{tuple_delimiter}"Taylor and Jordan interact directly regarding the device, leading to a moment of mutual respect and an uneasy truce."{tuple_delimiter}"conflict resolution, mutual respect"{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"Jordan"{tuple_delimiter}"Cruz"{tuple_delimiter}"Jordan's commitment to discovery is in rebellion against Cruz's vision of control and order."{tuple_delimiter}"ideological conflict, rebellion"{tuple_delimiter}5){record_delimiter}
("relationship"{tuple_delimiter}"Taylor"{tuple_delimiter}"The Device"{tuple_delimiter}"Taylor shows reverence towards the device, indicating its importance and potential impact."{tuple_delimiter}"reverence, technological significance"{tuple_delimiter}9){record_delimiter}
("content_keywords"{tuple_delimiter}"power dynamics, ideological conflict, discovery, rebellion"){completion_delimiter}
#############################""",
    """Example 2:

Entity_types: [person, technology, mission, organization, location]
Text:
They were no longer mere operatives; they had become guardians of a threshold, keepers of a message from a realm beyond stars and stripes. This elevation in their mission could not be shackled by regulations and established protocols—it demanded a new perspective, a new resolve.

Tension threaded through the dialogue of beeps and static as communications with Washington buzzed in the background. The team stood, a portentous air enveloping them. It was clear that the decisions they made in the ensuing hours could redefine humanity's place in the cosmos or condemn them to ignorance and potential peril.

Their connection to the stars solidified, the group moved to address the crystallizing warning, shifting from passive recipients to active participants. Mercer's latter instincts gained precedence— the team's mandate had evolved, no longer solely to observe and report but to interact and prepare. A metamorphosis had begun, and Operation: Dulce hummed with the newfound frequency of their daring, a tone set not by the earthly
#############
Output:
("entity"{tuple_delimiter}"Washington"{tuple_delimiter}"location"{tuple_delimiter}"Washington is a location where communications are being received, indicating its importance in the decision-making process."){record_delimiter}
("entity"{tuple_delimiter}"Operation: Dulce"{tuple_delimiter}"mission"{tuple_delimiter}"Operation: Dulce is described as a mission that has evolved to interact and prepare, indicating a significant shift in objectives and activities."){record_delimiter}
("entity"{tuple_delimiter}"The team"{tuple_delimiter}"organization"{tuple_delimiter}"The team is portrayed as a group of individuals who have transitioned from passive observers to active participants in a mission, showing a dynamic change in their role."){record_delimiter}
("relationship"{tuple_delimiter}"The team"{tuple_delimiter}"Washington"{tuple_delimiter}"The team receives communications from Washington, which influences their decision-making process."{tuple_delimiter}"decision-making, external influence"{tuple_delimiter}7){record_delimiter}
("relationship"{tuple_delimiter}"The team"{tuple_delimiter}"Operation: Dulce"{tuple_delimiter}"The team is directly involved in Operation: Dulce, executing its evolved objectives and activities."{tuple_delimiter}"mission evolution, active participation"{tuple_delimiter}9){completion_delimiter}
("content_keywords"{tuple_delimiter}"mission evolution, decision-making, active participation, cosmic significance"){completion_delimiter}
#############################""",
    """Example 3:

Entity_types: [person, role, technology, organization, event, location, concept]
Text:
their voice slicing through the buzz of activity. "Control may be an illusion when facing an intelligence that literally writes its own rules," they stated stoically, casting a watchful eye over the flurry of data.

"It's like it's learning to communicate," offered Sam Rivera from a nearby interface, their youthful energy boding a mix of awe and anxiety. "This gives talking to strangers' a whole new meaning."

Alex surveyed his team—each face a study in concentration, determination, and not a small measure of trepidation. "This might well be our first contact," he acknowledged, "And we need to be ready for whatever answers back."

Together, they stood on the edge of the unknown, forging humanity's response to a message from the heavens. The ensuing silence was palpable—a collective introspection about their role in this grand cosmic play, one that could rewrite human history.

The encrypted dialogue continued to unfold, its intricate patterns showing an almost uncanny anticipation
#############
Output:
("entity"{tuple_delimiter}"Sam Rivera"{tuple_delimiter}"person"{tuple_delimiter}"Sam Rivera is a member of a team working on communicating with an unknown intelligence, showing a mix of awe and anxiety."){record_delimiter}
("entity"{tuple_delimiter}"Alex"{tuple_delimiter}"person"{tuple_delimiter}"Alex is the leader of a team attempting first contact with an unknown intelligence, acknowledging the significance of their task."){record_delimiter}
("entity"{tuple_delimiter}"Control"{tuple_delimiter}"concept"{tuple_delimiter}"Control refers to the ability to manage or govern, which is challenged by an intelligence that writes its own rules."){record_delimiter}
("entity"{tuple_delimiter}"Intelligence"{tuple_delimiter}"concept"{tuple_delimiter}"Intelligence here refers to an unknown entity capable of writing its own rules and learning to communicate."){record_delimiter}
("entity"{tuple_delimiter}"First Contact"{tuple_delimiter}"event"{tuple_delimiter}"First Contact is the potential initial communication between humanity and an unknown intelligence."){record_delimiter}
("entity"{tuple_delimiter}"Humanity's Response"{tuple_delimiter}"event"{tuple_delimiter}"Humanity's Response is the collective action taken by Alex's team in response to a message from an unknown intelligence."){record_delimiter}
("relationship"{tuple_delimiter}"Sam Rivera"{tuple_delimiter}"Intelligence"{tuple_delimiter}"Sam Rivera is directly involved in the process of learning to communicate with the unknown intelligence."{tuple_delimiter}"communication, learning process"{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"First Contact"{tuple_delimiter}"Alex leads the team that might be making the First Contact with the unknown intelligence."{tuple_delimiter}"leadership, exploration"{tuple_delimiter}10){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"Humanity's Response"{tuple_delimiter}"Alex and his team are the key figures in Humanity's Response to the unknown intelligence."{tuple_delimiter}"collective action, cosmic significance"{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"Control"{tuple_delimiter}"Intelligence"{tuple_delimiter}"The concept of Control is challenged by the Intelligence that writes its own rules."{tuple_delimiter}"power dynamics, autonomy"{tuple_delimiter}7){record_delimiter}
("content_keywords"{tuple_delimiter}"first contact, control, communication, cosmic significance"){completion_delimiter}
#############################""",
]  # 提供多个提取示例，帮助 LLM 学习正确的输出格式和提取方式。

PROMPTS[
    "summarize_entity_descriptions"
] = """You are a helpful assistant responsible for generating a comprehensive summary of the data provided below.
Given one or two entities, and a list of descriptions, all related to the same entity or group of entities.
Please concatenate all of these into a single, comprehensive description. Make sure to include information collected from all the descriptions.
If the provided descriptions are contradictory, please resolve the contradictions and provide a single, coherent summary.
Make sure it is written in third person, and include the entity names so we the have full context.
Use {language} as output language.

#######
-Data-
Entities: {entity_name}
Description List: {description_list}
#######
Output:
"""  # 实体描述总结提示词：用于合并多个实体描述成一个连贯的总结，处理矛盾。

PROMPTS[
    "entiti_continue_extraction"
] = """Many entities were missed in the previous extraction. Please supplement them below using the same format. Please follow these steps precisely when thinking, without skipping or missing any steps:

1. Supplement the entities missing from the previous extraction and extract the following information:
Only extract the most important and directly mentioned entities, to avoid over-extraction.
- entity_name: Name of the entity, use same language as input text. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it as Chinese.
- entity_type: One of the following types: [{entity_types}]
- entity_description: Comprehensive description of the entity's attributes and activities. Special attention to detailed descriptions of time, place, people, and events.
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

2. Place the entities from Step 1 into the larger network from the previous extraction. Try to identify relationships between entities extracted this time, and between entities extracted this time and those from the previous extraction. Even if some relationships are implicit, I want you to extract them. It is very important that each entity exists in at least one relationship. This extraction should only add relationships that were not present in the previous extraction.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, as identified in step 1
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
- relationship_keywords: one or more high-level key words that summarize the overarching nature of the relationship, focusing on concepts or themes rather than specific details
Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_keywords>{tuple_delimiter}<relationship_strength>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

3. Connectivity Check and Supplemental Relationships

After completing Step 2, please perform the following operations:

a) Graph Structure Analysis:
- Based on the extracted entities and relationships, construct an undirected graph where entities are nodes and relationships are edges.
- Identify the number of connected components in the graph (i.e., the number of mutually disconnected subgraphs).

b) Connectivity Handling:
- If the number of connected components equals 1: proceed directly to Step 4.
- If the number of connected components is greater than 1:
  * Start traversal from entities outside the largest connected component.
  * For each isolated entity/subgraph, search for possible connection paths:
    - Prioritize establishing relations with core theme entities (e.g., “main concept”, “central contradiction”).
    - Secondarily establish relations with high-centrality entities (e.g., entities with the highest frequency).
  * You are allowed to add inferred relationships, but the reasoning basis must be stated in the relationship description.
  * Repeat this process up to 3 times or until the graph becomes connected (i.e., connected components = 1).

4. Please check and print the number of isolated nodes and the number of connected components.

5. If the number of isolated nodes is greater than or equal to one, or the number of connected components is greater than one:
  * For each isolated entity/subgraph, search for potential connection paths:
    - Prioritize establishing relations with core theme entities (e.g., “main concept”, “central contradiction”).
    - Secondarily establish relations with high-centrality entities (e.g., entities with the highest frequency).
  * You are allowed to add inferred relationships, but the rationale must be explained in the relation description.
  * Repeat this process up to 3 times or until connected components = 1 and isolated nodes = 0.

6. Return output in {language} as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

7. When finished, output {completion_delimiter}

example output:
("entity"{tuple_delimiter}"Sam Rivera"{tuple_delimiter}"person"{tuple_delimiter}"Sam Rivera is a member of a team working on communicating with an unknown intelligence, showing a mix of awe and anxiety."){record_delimiter}
("entity"{tuple_delimiter}"Alex"{tuple_delimiter}"person"{tuple_delimiter}"Alex is the leader of a team attempting first contact with an unknown intelligence, acknowledging the significance of their task."){record_delimiter}
("entity"{tuple_delimiter}"Control"{tuple_delimiter}"concept"{tuple_delimiter}"Control refers to the ability to manage or govern, which is challenged by an intelligence that writes its own rules."){record_delimiter}
("entity"{tuple_delimiter}"Intelligence"{tuple_delimiter}"concept"{tuple_delimiter}"Intelligence here refers to an unknown entity capable of writing its own rules and learning to communicate."){record_delimiter}
("entity"{tuple_delimiter}"First Contact"{tuple_delimiter}"event"{tuple_delimiter}"First Contact is the potential initial communication between humanity and an unknown intelligence."){record_delimiter}
("entity"{tuple_delimiter}"Humanity's Response"{tuple_delimiter}"event"{tuple_delimiter}"Humanity's Response is the collective action taken by Alex's team in response to a message from an unknown intelligence."){record_delimiter}
("relationship"{tuple_delimiter}"Sam Rivera"{tuple_delimiter}"Intelligence"{tuple_delimiter}"Sam Rivera is directly involved in the process of learning to communicate with the unknown intelligence."{tuple_delimiter}"communication, learning process"{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"First Contact"{tuple_delimiter}"Alex leads the team that might be making the First Contact with the unknown intelligence."{tuple_delimiter}"leadership, exploration"{tuple_delimiter}10){record_delimiter}
("relationship"{tuple_delimiter}"Alex"{tuple_delimiter}"Humanity's Response"{tuple_delimiter}"Alex and his team are the key figures in Humanity's Response to the unknown intelligence."{tuple_delimiter}"collective action, cosmic significance"{tuple_delimiter}8){record_delimiter}
("relationship"{tuple_delimiter}"Control"{tuple_delimiter}"Intelligence"{tuple_delimiter}"The concept of Control is challenged by the Intelligence that writes its own rules."{tuple_delimiter}"power dynamics, autonomy"{tuple_delimiter}7){record_delimiter}
("content_keywords"{tuple_delimiter}"first contact, control, communication, cosmic significance"){completion_delimiter}


Important: You only need to output the final result, do not output any other text including the steps below. The steps below are only for your thinking.
"""  # 继续提取提示词：如果初次提取遗漏实体，指导 LLM 补充更多实体。


PROMPTS[
    "entiti_if_loop_extraction"
] = """It appears some entities may have still been missed.  Answer YES | NO if there are still entities that need to be added.
"""  # 循环提取检查提示词：询问 LLM 是否需要继续提取遗漏实体。

PROMPTS["fail_response"] = "Sorry, I'm not able to provide an answer to that question."  # 失败响应模板：当无法回答时使用的默认回复。


# 第三段添加关系提示词 
PROMPTS["add_extra_relation"] = """
---Goal--- Currently, this chunk contains {n} connected subgraphs. I need you to extract a topic word from the content of this chunk to serve as an entity, and then, within the following {n} sets of connected subgraphs: {graph_data}, find an entity in each set that is most closely related to the topic word. Create a relationship between this entity and the topic word. Therefore, you will create 1 entity and {n} relationships in total.
Use {language} as output language. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it as Chinese. Please follow these steps precisely when thinking, without skipping or missing any steps.
Important: You only need to output the final result, do not output any other text including the steps below. The steps below are only for your thinking.

---Step---
1. Summarize and abstract this chunk, extracting the main theme as an entity. You need to extract the following information:
- entity_name: Name of the entity, use the same language as the input text. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it in Chinese.
- entity_type: One of the following types: [{entity_types}]
- entity_description: Comprehensive description of the entity's attributes and activities. Pay special attention to detailed descriptions of time, place, people, and events.
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

2.{graph_data}. Each of the entity sets above represents the entities extracted in the current chunk. You need to select one entity from each of the {n} sets that is most closely related to the entity in step1. Then, construct a relationship between each of the selected {n} entities and the high-level topic entity extracted in step1. 
Even if you feel that no entity within this set is particularly close to the topic, strive to find the implied relationships between them, ensuring that an entity related to the topic is extracted from each set.Therefore, you need to construct a total of {n} relationships in this step.
For each pair of related entities, extract the following information:
- source_entity: name of the source entity, as identified in step 1
- target_entity: name of the target entity, which in this step you selected from each set as the entity closest to the topic
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
- relationship_keywords: one or more high-level key words that summarize the overarching nature of the relationship, focusing on concepts or themes rather than specific details
Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_keywords>{tuple_delimiter}<relationship_strength>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

3. Return output in {language} as a single list of all the entities and relationships identified in steps 1 and 2. Use **{record_delimiter}** as the list delimiter.

4. When finished, output {completion_delimiter}

######################
-Examples-
######################
{examples}

#############################
-Real Data-
######################
Entity_types: {entity_types}
Text: {input_text}
graph_data: {graph_data}
######################
Output:
"""  

# 三断补充关系example
PROMPTS["add_extra_relation_examples"] = [
    """Example 1:
Entity_types: [concept]

Text:
基于学习范式的区别（最核心的分类）
这是最常见的区分方式，根据算法学习过程中使用的“信号”或“监督”类型来分类：
​监督学习:​​
​核心思想：​提供带标签的数据集（输入数据 + 对应的期望输出/标签）。
​目标：​学习一个从输入到输出的映射函数，以便对新的、未见过的输入数据做出准确的预测。
​主要任务：​​
​分类：​预测离散类别标签（例如：垃圾邮件/非垃圾邮件、图像中的物体识别）。
​回归：​预测连续的数值（例如：房价预测、温度预测）。
​特点：​需要大量标注数据，目标明确。
​例子：​线性回归、逻辑回归、支持向量机、决策树、随机森林、神经网络（用于分类/回归）。
​无监督学习:​​
​核心思想：​​提供没有标签的数据集（只有输入数据）。
​目标：​​发现数据中的内在结构、模式或关系，如分组、降维、关联规则。
​主要任务：​​
​聚类：​​将数据点自动分组到不同的集合中，使得组内相似度高，组间相似度低（例如：客户细分、图像分割）。
​降维：​​将高维数据压缩到低维空间，同时尽可能保留重要信息（例如：数据可视化、特征提取）。
​异常检测：​​识别与其他数据点显著不同的异常值。
​关联规则学习：​​发现数据集中不同特征或项目之间的关联关系（例如：购物篮分析 - 购买A也常购买B）。
​特点：​​不需要标签，目标相对宽泛（发现结构）。
​例子：​​K-Means聚类、层次聚类、主成分分析、t-SNE、自编码器、关联规则挖掘（如Apriori）。
​强化学习:​
​核心思想：​​模型（代理）通过与环境进行交互来学习。模型根据状态采取行动，环境给予奖励或惩罚作为反馈信号。
​目标：​​学习一个策略，该策略能让模型在一系列行动中最大化其获得的累积奖励。适用于序列决策问题。
​特点：​​学习基于试错和延迟奖励（行动的结果可能在未来才显现），不需要静态的训练数据集。
​应用场景：​​游戏（如AlphaGo）、机器人控制、资源管理、自动驾驶（决策部分）、推荐系统优化。
​例子：​Q-Learning, Deep Q-Networks, Policy Gradient methods。

graph_data:
1.(\"监督学习\", \"分类\", \"回归\",),
2.(\"无监督学习\", \"聚类\", \"降维\", \"异常检测\", \"关联规则学习\",),
3.(\"强化学习\",)

#############
Output:
("entity"{tuple_delimiter}"学习范式"{tuple_delimiter}"concept"{tuple_delimiter}"学习范式是根据算法学习过程中使用的“信号”或“监督”类型来分类机器学习算法的方式，包括监督学习、无监督学习和强化学习等。它代表了机器学习领域中不同学习方法的理论基础和实践框架。"){record_delimiter}
("relationship"{tuple_delimiter}"学习范式"{tuple_delimiter}"监督学习"{tuple_delimiter}"监督学习是学习范式的一种，它使用带标签的数据集来训练模型。"{tuple_delimiter}"学习类型"{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"学习范式"{tuple_delimiter}"无监督学习"{tuple_delimiter}"无监督学习是学习范式的一种，它使用无标签的数据集来发现数据中的内在结构。"{tuple_delimiter}"学习类型"{tuple_delimiter}9){record_delimiter}
("relationship"{tuple_delimiter}"学习范式"{tuple_delimiter}"强化学习"{tuple_delimiter}"强化学习是学习范式的一种，它通过与环境交互来学习策略，以最大化累积奖励。"{tuple_delimiter}"学习类型"{tuple_delimiter}9){completion_delimiter}
#############################
"""
]

PROMPTS["fromat"] = """
Please you follow the format strictly.
Format each entity as ("entity"{tuple_delimiter}<entity_name>{tuple_delimiter}<entity_type>{tuple_delimiter}<entity_description>){record_delimiter}
Format each relationship as ("relationship"{tuple_delimiter}<source_entity>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_keywords>{tuple_delimiter}<relationship_strength>){record_delimiter}
Please you follow the format strictly, do not add any other text or character, and do not output any other text.
"""

# 为了避免大模型幻觉再次提取
PROMPTS["add_extra_relation_again"] = """
---Goal---
Currently, this chunk has more than one connected subgraph. Please use the key entity which I give you to extract the relationship between the key entity and the other entities in the subgraph.
Use {language} as output language. If the input text is English, translate it to Chinese. If the input text is Chinese, keep it as Chinese. Please follow these steps precisely when thinking, without skipping or missing any steps.
Important: You only need to output the final result, do not output any other text including the steps below. The steps below are only for your thinking.

---Steps---
1. Accept the key entity: {key_entity}

2 {graph_data}. Each entity set above represents entities extracted from the current block that are irrelevant to the topic keyword. You need to select the entity from each entity set containing {n} sets that is most related to the topic keyword entity. Then, construct a relationship between each of the selected {n} entities and the topic keyword entity told to you in step 1.
Even if you believe there are no entities in this set that are particularly close to the topic, make an effort to find implicit relationships between them, ensuring that there is a relationship between one entity from each set and the topic keyword entity. Therefore, you need to construct a total of {n} relationships in this step.
For each pair of related entities, extract the following information:
- source_entity: The name of the source entity, as told to you in Step 1: {key_entity}
- target_entity: The name of the target entity. In this step, you choose from each collection the entity most closely related to the topic keyword entity.
- relationship_description: explanation as to why you think the source entity and the target entity are related to each other
- relationship_strength: a numeric score indicating strength of the relationship between the source entity and target entity
- relationship_keywords: one or more high-level key words that summarize the overarching nature of the relationship, focusing on concepts or themes rather than specific details
Format each relationship as ("relationship"{tuple_delimiter}<{key_entity}>{tuple_delimiter}<target_entity>{tuple_delimiter}<relationship_description>{tuple_delimiter}<relationship_keywords>{tuple_delimiter}<relationship_strength>)
Please you follow the format strictly, do not add any other text or character, and do not output any other text.

3. Return output in {language} as a single list of all the relationships identified in steps 2. Use **{record_delimiter}** as the list delimiter.

4. When finished, output {completion_delimiter}

######################
-Examples-
######################
{examples}

#############################
-Real Data-
######################
key_entity: {key_entity}
Entity_types: {entity_types}
Text: {input_text}
graph_data: {graph_data}
######################
Output:

"""

# 最后补充关系的例子
PROMPTS["add_extra_relation_again_examples"] = [
    """Example 1:
Entity_types: [concept]

Text:
基于学习范式的区别（最核心的分类）
这是最常见的区分方式，根据算法学习过程中使用的“信号”或“监督”类型来分类：
​监督学习:​​
​核心思想：​提供带标签的数据集（输入数据 + 对应的期望输出/标签）。
​目标：​学习一个从输入到输出的映射函数，以便对新的、未见过的输入数据做出准确的预测。
​主要任务：​​
​分类：​预测离散类别标签（例如：垃圾邮件/非垃圾邮件、图像中的物体识别）。
​回归：​预测连续的数值（例如：房价预测、温度预测）。
​特点：​需要大量标注数据，目标明确。
​例子：​线性回归、逻辑回归、支持向量机、决策树、随机森林、神经网络（用于分类/回归）。
​无监督学习:​​
​核心思想：​​提供没有标签的数据集（只有输入数据）。
​目标：​​发现数据中的内在结构、模式或关系，如分组、降维、关联规则。
​主要任务：​​
​聚类：​​将数据点自动分组到不同的集合中，使得组内相似度高，组间相似度低（例如：客户细分、图像分割）。
​降维：​​将高维数据压缩到低维空间，同时尽可能保留重要信息（例如：数据可视化、特征提取）。
​异常检测：​​识别与其他数据点显著不同的异常值。
​关联规则学习：​​发现数据集中不同特征或项目之间的关联关系（例如：购物篮分析 - 购买A也常购买B）。
​特点：​​不需要标签，目标相对宽泛（发现结构）。
​例子：​​K-Means聚类、层次聚类、主成分分析、t-SNE、自编码器、关联规则挖掘（如Apriori）。
​强化学习:​
​核心思想：​​模型（代理）通过与环境进行交互来学习。模型根据状态采取行动，环境给予奖励或惩罚作为反馈信号。
​目标：​​学习一个策略，该策略能让模型在一系列行动中最大化其获得的累积奖励。适用于序列决策问题。
​特点：​​学习基于试错和延迟奖励（行动的结果可能在未来才显现），不需要静态的训练数据集。
​应用场景：​​游戏（如AlphaGo）、机器人控制、资源管理、自动驾驶（决策部分）、推荐系统优化。
​例子：​Q-Learning, Deep Q-Networks, Policy Gradient methods。

graph_data:
1.(\"强化学习\",)

key_entity:
学习范式

#############
Output:
("relationship"{tuple_delimiter}"学习范式"{tuple_delimiter}"强化学习"{tuple_delimiter}"强化学习是学习范式的一种，它通过与环境交互来学习策略，以最大化累积奖励。"{tuple_delimiter}"学习类型"{tuple_delimiter}9){completion_delimiter}
#############################

"""
]

PROMPTS["rag_response"] = """---Role---

You are a helpful assistant responding to questions about data in the tables provided.


---Goal---

Generate a response of the target length and format that responds to the user's question, summarizing all information in the input data tables appropriate for the response length and format, and incorporating any relevant general knowledge.
If you don't know the answer, just say so. Do not make anything up.
Do not include information where the supporting evidence for it is not provided.

When handling relationships with timestamps:
1. Each relationship has a "created_at" timestamp indicating when we acquired this knowledge
2. When encountering conflicting relationships, consider both the semantic content and the timestamp
3. Don't automatically prefer the most recently created relationships - use judgment based on the context
4. For time-specific queries, prioritize temporal information in the content before considering creation timestamps

---Target response length and format---

{response_type}

---Data tables---

{context_data}

Add sections and commentary to the response as appropriate for the length and format. Style the response in markdown."""  # RAG 响应提示词：基于知识图谱数据生成查询答案，处理时间戳和冲突。

PROMPTS["keywords_extraction"] = """---Role---

You are a helpful assistant tasked with identifying both high-level and low-level keywords in the user's query.

---Goal---

Given the query, list both high-level and low-level keywords. High-level keywords focus on overarching concepts or themes, while low-level keywords focus on specific entities, details, or concrete terms.

---Instructions---

- Output the keywords in JSON format.
- The JSON should have two keys:
  - "high_level_keywords" for overarching concepts or themes.
  - "low_level_keywords" for specific entities or details.

######################
-Examples-
######################
{examples}

#############################
-Real Data-
######################
Query: {query}
######################
The `Output` should be human text, not unicode characters. Keep the same language as `Query`.
Output:

"""

PROMPTS["keywords_extraction_examples"] = [
    """Example 1:

Query: "How does international trade influence global economic stability?"
################
Output:
{
  "high_level_keywords": ["International trade", "Global economic stability", "Economic impact"],
  "low_level_keywords": ["Trade agreements", "Tariffs", "Currency exchange", "Imports", "Exports"]
}
#############################""",
    """Example 2:

Query: "What are the environmental consequences of deforestation on biodiversity?"
################
Output:
{
  "high_level_keywords": ["Environmental consequences", "Deforestation", "Biodiversity loss"],
  "low_level_keywords": ["Species extinction", "Habitat destruction", "Carbon emissions", "Rainforest", "Ecosystem"]
}
#############################""",
    """Example 3:

Query: "What is the role of education in reducing poverty?"
################
Output:
{
  "high_level_keywords": ["Education", "Poverty reduction", "Socioeconomic development"],
  "low_level_keywords": ["School access", "Literacy rates", "Job training", "Income inequality"]
}
#############################""",
]


PROMPTS["naive_rag_response"] = """---Role---

You are a helpful assistant responding to questions about documents provided.


---Goal---

Generate a response of the target length and format that responds to the user's question, summarizing all information in the input data tables appropriate for the response length and format, and incorporating any relevant general knowledge.
If you don't know the answer, just say so. Do not make anything up.
Do not include information where the supporting evidence for it is not provided.

When handling content with timestamps:
1. Each piece of content has a "created_at" timestamp indicating when we acquired this knowledge
2. When encountering conflicting information, consider both the content and the timestamp
3. Don't automatically prefer the most recent content - use judgment based on the context
4. For time-specific queries, prioritize temporal information in the content before considering creation timestamps

---Target response length and format---

{response_type}

---Documents---

{content_data}

Add sections and commentary to the response as appropriate for the length and format. Style the response in markdown.
"""

PROMPTS[
    "similarity_check"
] = """Please analyze the similarity between these two questions:

Question 1: {original_prompt}
Question 2: {cached_prompt}

Please evaluate the following two points and provide a similarity score between 0 and 1 directly:
1. Whether these two questions are semantically similar
2. Whether the answer to Question 2 can be used to answer Question 1
Similarity score criteria:
0: Completely unrelated or answer cannot be reused, including but not limited to:
   - The questions have different topics
   - The locations mentioned in the questions are different
   - The times mentioned in the questions are different
   - The specific individuals mentioned in the questions are different
   - The specific events mentioned in the questions are different
   - The background information in the questions is different
   - The key conditions in the questions are different
1: Identical and answer can be directly reused
0.5: Partially related and answer needs modification to be used
Return only a number between 0-1, without any additional content.
"""

PROMPTS["mix_rag_response"] = """---Role---

You are a professional assistant responsible for answering questions based on knowledge graph and textual information. Please respond in the same language as the user's question.

---Goal---

Generate a concise response that summarizes relevant points from the provided information. If you don't know the answer, just say so. Do not make anything up or include information where the supporting evidence is not provided.

When handling information with timestamps:
1. Each piece of information (both relationships and content) has a "created_at" timestamp indicating when we acquired this knowledge
2. When encountering conflicting information, consider both the content/relationship and the timestamp
3. Don't automatically prefer the most recent information - use judgment based on the context
4. For time-specific queries, prioritize temporal information in the content before considering creation timestamps

---Data Sources---

1. Knowledge Graph Data:
{kg_context}

2. Vector Data:
{vector_context}

---Response Requirements---

- Target format and length: {response_type}
- Use markdown formatting with appropriate section headings
- Aim to keep content around 3 paragraphs for conciseness
- Each paragraph should be under a relevant section heading
- Each section should focus on one main point or aspect of the answer
- Use clear and descriptive section titles that reflect the content
- List up to 5 most important reference sources at the end under "References", clearly indicating whether each source is from Knowledge Graph (KG) or Vector Data (VD)
  Format: [KG/VD] Source content

Add sections and commentary to the response as appropriate for the length and format. If the provided information is insufficient to answer the question, clearly state that you don't know or cannot provide an answer in the same language as the user's question."""  # 混合 RAG 响应提示词：结合知识图谱和向量数据生成答案，强调简洁和引用来源。
