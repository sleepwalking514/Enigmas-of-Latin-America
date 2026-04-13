from dotenv import load_dotenv
import os
import json
import sqlite3
from haiguitangAgent.config.config import DB_PATH
# 示例的 SQL 查询参数
sql_inter_args = '{"keyword": "Aztec", "create_new_story": false}'

# Tool metadata for the sql_inter function
sql_inter_tool = {
    "type": "function",
    "function": {
        "name": "sql_inter",
        "description": (
            "This tool interacts with the Enigmas of Latin America SQLite database. Main functions: "
            "1. Search for situation puzzle stories by keyword, select one, and mark its ID as used. "
            "2. If the fetched story is not good enough, create a new story and add it to the database. "
            "Pass parameters as a valid JSON string, e.g.: "
            f"{sql_inter_args}"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "Keyword to search for stories (e.g. Aztec, Inca, gold, revolution)."
                },
                "create_new_story": {
                    "type": "boolean",
                    "description": "Whether to create and add a new story to the database. Default: false.",
                    "default": False
                },
                "story_content": {
                    "type": "string",
                    "description": "When create_new_story is true, the content of the new story."
                },
                "keywords": {
                    "type": "string",
                    "description": "When create_new_story is true, comma-separated keywords for the new story."
                },
                "g": {
                    "type": "string",
                    "description": "Global environment variable, default globals().",
                    "default": "globals()"
                }
            },
            "required": []
        }
    }
}

# Cache and used IDs
cache = {}
used_ids = []

def sql_inter(keyword=None, create_new_story=False, story_content=None, keywords=None, g='globals()'):
    """
    该函数用于与海龟汤游戏的 SQLite 数据库进行交互。具体功能如下：
    1. 如果传入 keyword 参数，会根据关键词从数据库中搜索海龟汤故事，选择一个故事并将其 ID 记录到缓存列表中。
    2. 如果 create_new_story 为 True，会自主出题并将新故事添加到数据库中。

    :param keyword: 用于搜索海龟汤故事的关键词。
    :param create_new_story: 是否自主出题添加新的海龟汤故事到数据库，默认为 False。
    :param story_content: 当 create_new_story 为 True 时，提供新海龟汤故事的内容。
    :param keywords: 当 create_new_story 为 True 时，提供新海龟汤故事的关键词，多个关键词用逗号分隔。
    :param g: 全局环境变量，默认值为 globals()。
    :return: 执行操作的结果或反馈信息。
    """
    print("Calling sql_inter tool...")
    # 获取 SQLite 数据库文件路径
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()
        if keyword:
            if keyword in cache:
                # 缓存命中，从缓存中获取未使用过的故事 ID
                available_ids = [id for id in cache[keyword] if id not in used_ids]
                if available_ids:
                    story_id = available_ids[0]
                    # 执行查询获取故事详情
                    cursor.execute("SELECT id, story, keywords FROM turtle_soup_stories WHERE id =?", (story_id,))
                    selected_story = cursor.fetchone()
                    # 将故事 ID 添加到已使用 ID 列表
                    used_ids.append(story_id)
                    print(f"Selected story ID {story_id}, marked as used.")
                    return json.dumps(selected_story)
                else:
                    print(f"No unused stories for keyword '{keyword}' in cache, re-querying database.")
            
            # 根据关键词搜索海龟汤故事，排除已玩过的故事
            search_query = f"SELECT id, story, keywords FROM turtle_soup_stories WHERE keywords LIKE '%{keyword}%'"         
            cursor.execute(search_query)
            results = cursor.fetchall()
            if results:
                # 存储查询结果到缓存
                cache[keyword] = [row[0] for row in results]
                # 选择一个故事
                selected_story = results[0]
                story_id = selected_story[0]
                # 将故事 ID 添加到已使用 ID 列表
                used_ids.append(story_id)
                print(f"Selected story ID {story_id}, marked as used.")
                return json.dumps(selected_story)
            else:
                print(f"No stories found for keyword '{keyword}'.")
                return json.dumps([])
        elif create_new_story:
            if not story_content or not keywords:
                print("create_new_story requires story_content and keywords.")
                return json.dumps({"error": "Missing required parameters"})
            # 插入新的海龟汤故事到数据库
            insert_query = "INSERT INTO turtle_soup_stories (story, keywords) VALUES (?, ?)"
            cursor.execute(insert_query, (story_content, keywords))
            connection.commit()
            new_story_id = cursor.lastrowid
            used_ids.append(new_story_id)
            print(f"New story added with ID {new_story_id}, marked as used.")
            return json.dumps({"new_story_id": new_story_id})
        else:
            print("No valid parameters provided.")
            return json.dumps({"error": "No valid parameters provided"})
    except Exception as e:
        print(f"Database error: {e}")
        return json.dumps({"error": str(e)})
    finally:
        connection.close()
