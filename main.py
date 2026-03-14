# main.py

from agent.agent_core import handle_user_message
from agent.memory import UserMemory
from llm_client import GroqLLaMAClient
from dotenv import load_dotenv


def main():
    load_dotenv()

    memory = UserMemory()
    llm_client = GroqLLaMAClient(
    model_name="llama-3.1-8b-instant"
)


    print("Healthify (Local Test Mode)")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() in ["exit", "quit"]:
            break

        response = handle_user_message(
            user_message=user_input,
            memory=memory,
            llm_client=llm_client
        )

        print(f"Healthify: {response}\n")


if __name__ == "__main__":
    main()
