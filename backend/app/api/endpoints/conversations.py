from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.core.database import get_db
from app.models.conversation import Conversation, Message
from app.schemas.conversation import ConversationCreate, ConversationResponse, MessageResponse, MessageCreate

router = APIRouter()

@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conv_in: ConversationCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new conversation.
    """
    new_conv = Conversation(title=conv_in.title)
    db.add(new_conv)
    await db.commit()
    await db.refresh(new_conv)
    return new_conv

@router.get("/", response_model=List[ConversationResponse])
async def list_conversations(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    List recent conversations.
    """
    result = await db.execute(
        select(Conversation).offset(skip).limit(limit).order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()
    return conversations

@router.get("/{conversation_id}", response_model=List[MessageResponse])
async def get_conversation_history(
    conversation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get message history for a specific conversation.
    """
    # check if conversation exists
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # get messages
    result_msgs = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
    )
    messages = result_msgs.scalars().all()
    return messages

from fastapi.responses import StreamingResponse
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.llm.gateway import MockLLMGateway, OllamaLLMGateway

def get_llm_gateway():
    if settings.LLM_PROVIDER == "ollama":
        return OllamaLLMGateway(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL
        )
    return MockLLMGateway()

# Initialize Gateway based on config
llm_gateway = get_llm_gateway()

@router.post("/{conversation_id}/messages")
async def send_message(
    conversation_id: str,
    msg_in: MessageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message to the AI and get a streaming response.
    1. Save User Message
    2. Get History
    3. Stream AI Response
    4. Save AI Message
    """
    # 1. Verify Conversation
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # 2. Save User Message
    user_msg = Message(
        conversation_id=conversation_id,
        role="user",
        content=msg_in.content
    )
    db.add(user_msg)
    await db.commit()
    await db.refresh(user_msg)

    # 3. Get History for context
    # (We fetch updated history including the message we just added)
    history_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
    )
    history_objs = history_result.scalars().all()
    
    # Convert to format expected by LLM (list of dicts)
    history_data = [{"role": m.role, "content": m.content} for m in history_objs]
    
    # Release Read Lock!
    # SQLite often locks on read transactions if not committed, preventing the inner session from writing.
    await db.commit()

    # 4. Stream & Persist Generator
    async def stream_response_generator():
        full_response = ""
        try:
            # Stream tokens
            async for token in llm_gateway.stream_response(msg_in.content, history_data):
                full_response += token
                yield token
            
            # After stream ends, save the AI message.
            async with AsyncSessionLocal() as session:
                ai_msg = Message(
                    conversation_id=conversation_id,
                    role="assistant",
                    content=full_response
                )
                session.add(ai_msg)
                await session.commit()
        except Exception as e:
            # Log error in console/file
            print(f"Streaming Error: {e}")
            # Yield error for frontend to see
            yield f"\n[INTERNAL ERROR: {str(e)}]"

    return StreamingResponse(stream_response_generator(), media_type="text/plain")
