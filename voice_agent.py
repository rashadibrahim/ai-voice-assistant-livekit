from dotenv import load_dotenv
from livekit import agents, rtc
from livekit.agents import AgentServer,AgentSession, Agent, room_io
from livekit.plugins import groq, silero, noise_cancellation, deepgram
from livekit.agents import ConversationItemAddedEvent
from agent_tools import get_tools
# from livekit.plugins.turn_detector.multilingual import MultilingualModel
import os
load_dotenv()

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""
            You are a helpful voice AI assistant.
            You can assist users with a variety of tasks using the available tools.
            Always use the tools when appropriate.
            Be polite and concise in your responses.
            """,
            tools = get_tools()
        )
    
    

    

server = AgentServer()

@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        vad=silero.VAD.load(),
        stt= groq.STT(
          model="whisper-large-v3",
          language="en",
        ),
        llm=groq.LLM(model="qwen/qwen3-32b"),
        tts=deepgram.TTS(
            model="aura-asteria-en",
        ),
        turn_detection="vad", # MultilingualModel()
    )
    session._on_audio_input_changed()
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )

    @session.on("conversation_item_added")
    def on_conversation_item_added(event: ConversationItemAddedEvent):
        # role: assistant or user
        print(f"Conversation item added from {event.item.role}: {event.item.text_content}. interrupted: {event.item.interrupted}")
        # print the text
        # for content in event.item.content:
        #     print(content)
    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)