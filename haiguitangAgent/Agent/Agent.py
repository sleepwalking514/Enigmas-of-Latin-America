import os
from dotenv import load_dotenv
import openai
import json
from haiguitangAgent.sql_tool.sql_tool import sql_inter, sql_inter_tool
from haiguitangAgent.config.config import DS_API_KEY, DS_BASE_URL, DS_MODEL, OPENAI_API_KEY, OPENAI_MODEL, OPENAI_BASE_URL
from haiguitangAgent.Agent.prompt import agent_prompt
from rich.console import Console
from haiguitangAgent.Memory.Memory import Memory


class TurtleSoupAgent:
    def __init__(self, api_key=OPENAI_API_KEY, model=OPENAI_MODEL, base_url=OPENAI_BASE_URL, messages=None):
        # api_key=DS_API_KEY, model=DS_MODEL, base_url=DS_BASE_URL,

        if api_key is not None:
            self.api_key = api_key
            print(f"api_key: {self.api_key}")
        else:
            self.api_key = os.getenv("API_KEY")
        
        if model is not None:
            self.model = model
            print(f"model: {self.model}")
        else:
            self.model = os.getenv("MODEL")

        if base_url is not None:
            self.base_url = base_url
            print(f"base_url: {self.base_url}")
        else:
            self.base_url = os.getenv("BASE_URL") 
        self.memory = Memory()
        self.memory.reset()
        self.hint_chances = 2
        self.memory.set_left_hint_chance(self.hint_chances)

        if messages is not None:
            self.messages = messages
        else:
            self.messages = [{"role": "system", "content": agent_prompt}] + self.memory.to_messages()

        self.client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
        print(f"client: {self.client}")

    def get_hint_chances(self):
        return self.hint_chances

    def chat(self, question):
        console = Console()
        self.messages.append({"role": "user", "content": question})
        # Trim message history if too long
        if len(self.messages) >= 40:
            self.messages = self.messages.pop(2) 
        
        response = chat_base(messages=self.messages, 
                                client=self.client, 
                                model=self.model)
        print(f"response: {response}")
        if response is None:
            return {
                "status": "error",
                "message": "No valid response received",
                "memory": self.memory,
                "response_content": None
            }
        content = response.choices[0].message.content
        # Extract JSON from ```json ``` code blocks if present
        if '```json' in content and '```' in content:
            content = content.split('```json')[1].split('```')[0].strip()
        try:
            # Convert Python-style True/False/None to JSON standard true/false/null
            json_content = content.replace(': True', ': true').replace(': False', ': false').replace(': None', ': null')
            response_data = json.loads(json_content)
            if not isinstance(response_data, dict):
                raise ValueError(f"Expected JSON object, got: {type(response_data).__name__}")
            should_reset = response_data.get("new_game", False)
            if should_reset:
                self.memory.reset()
                self.hint_chances = 2
                self.memory.set_left_hint_chance(self.hint_chances)
                print("Memory reset, starting new game.")
            if "story" in response_data and "truth" in response_data:
                self.memory.store_story_and_truth(response_data["story"], response_data["truth"])
                self.memory.set_left_hint_chance(self.hint_chances)
                self.messages[1:2] = self.memory.to_messages()
            elif response_data.get("user_known_info"):
                self.memory.add_user_known_info(response_data["user_known_info"])
            if response_data.get("is_hint", False):
                self.hint_chances = max(0, self.hint_chances - 1)
                self.memory.set_left_hint_chance(self.hint_chances)
            console.print("**Game Master**:", response_data.get("response_for_user", content))
            response_message = response_data.get("response_for_user", content)
        except (json.JSONDecodeError, ValueError):
            console.print("**Game Master (raw)**:", content)
            response_message = content


        self.messages.append(response.choices[0].message)
        return {
            "status": "success",
            "message": response_message,
            "memory": self.memory,
            "response_content": content
        }


tools = [sql_inter_tool]
def chat_base(messages, client, model):
    """
    Get one model response. If it requests tool calls,
    repeatedly call create_function_response_messages until done.
    """
    client = client
    model = model
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
        )
    except Exception as e:
        print("Model API error: " + str(e))
        return None

    if response.choices[0].finish_reason == "tool_calls":
        print("[Debug] Tool call requested, processing...")
        print(response)
        print("=============================================")
        while True:
            messages = create_function_response_messages(messages, response)
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools,
            )

            if response.choices[0].finish_reason != "tool_calls":
                break
    return response

def create_function_response_messages(messages, response):
    """
    Call external tools and update the message list.
    :param messages: Original message list
    :param response: Model response containing tool call requests
    :return: messages with tool results appended
    """

    available_functions = {
        "sql_inter": sql_inter,
    }
    
    # 提取function call messages
    function_call_messages = response.choices[0].message.tool_calls

    # 将function call messages追加到消息列表中
    messages.append(response.choices[0].message.model_dump())

    for function_call_message in function_call_messages:
        tool_name = function_call_message.function.name
        tool_args = json.loads(function_call_message.function.arguments)       
        fuction_to_call = available_functions[tool_name]
        try:
            tool_args['g'] = globals()
            # 运行调用的tool
            function_response = fuction_to_call(**tool_args)
        except Exception as e:
            function_response = "Function error: " + str(e)

        # 拼接消息队列
        messages.append(
            {
                "role": "tool",
                "content": function_response,
                "tool_call_id": function_call_message.id,
            }
        )
        
    return messages     


if __name__ == "__main__":
    assistant = TurtleSoupAgent()
    assistant.chat("I want to play a story about gold")