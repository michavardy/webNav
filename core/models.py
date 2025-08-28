from pydantic import BaseModel, Field
from typing import Literal, Dict, Any, Optional, Union, List
from enum import Enum
from datetime import datetime
import uuid
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, PydanticOutputParser
from langchain_core.runnables import Runnable
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceInferenceAPIEmbeddings
from langchain_community.llms import HuggingFaceEndpoint # If you want to use HF LLMs
from langchain_core.prompts import StringPromptTemplate
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
PromptTemplateTypes = Union[ChatPromptTemplate, Runnable, str]
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings # Or any other Embeddings class you use
from langchain_core.documents import Document # To potentially work with Documents directly
from typing import List, Dict, Any, Type, Optional, Union
from pydantic import BaseModel


class AI:
    class MessageType(str, Enum):
        HUMAN_SYSTEM = "human_system"
        SIMPLE = "simple"

        @classmethod
        def default(cls):
            return cls.HUMAN_SYSTEM

    class LLMModel(str, Enum):
        GPT_3_5_TURBO = "gpt-3.5-turbo"
        GPT_4_OMNI = "gpt-4o"
        GPT_4_OMNI_MINI = "gpt-4o-mini"
        
        @classmethod
        def default(cls):
            return cls.GPT_3_5_TURBO

    class EmbeddingModel(str, Enum):
        OPENAI_TEXT_EMBEDDING_3_SMALL = "text-embedding-3-small"
        OPENAI_TEXT_EMBEDDING_3_LARGE = "text-embedding-3-large"

        @classmethod
        def default(cls):
            return cls.OPENAI_TEXT_EMBEDDING_3_SMALL
    
    def __init__(self):
        load_dotenv()
        self._embeddings = self._load_embedding_model(self.EmbeddingModel.default())
        self.vector_db = None
        self.retriever = None
    
    def vector_db_load(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 100):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks: List[Document] = text_splitter.create_documents([text])
        self.vector_db = InMemoryVectorStore.from_documents(chunks, self._embeddings)
        self.retriever = self.vector_db.as_retriever(search_kwargs={"k": 4})
        
    def get_retriever(self, k: int = 3):
        if self.vector_db is None:
            raise ValueError("Vector database not initialized. Call vector_db_load first.")
        return self.vector_db.as_retriever(search_kwargs={"k": k})


    def query(
            self, 
            prompt: PromptTemplateTypes, 
            prompt_args: Optional[Dict[str, Any]] = {}, 
            structured_output_class: Optional[BaseModel] = None, 
            message_type: Optional[MessageType] = MessageType.default(),
            system_message: Optional[str] ="You are a helpful assistant that provides accurate information in the requested format.",
            model: Optional[LLMModel] = LLMModel.default(), 
            **kwargs: Any
            ) -> Union[str, BaseModel]:
        
        model_instance = self._load_llm_model(model, **kwargs)
        prompt_template = self._load_prompt_template(prompt, bool(structured_output_class), system_message, message_type)
        if structured_output_class is not None:
            model_instance = model_instance.with_structured_output(structured_output_class)
        chain: Runnable[Dict[str, Any], BaseModel] = prompt_template | model_instance
        result = chain.invoke(prompt_args)
        return result


    def embed(
            self,
            text: str,  
            model: EmbeddingModel=EmbeddingModel.default(), 
            **kwargs: Any
            ) -> list[float]:
        embedding_model_instance = self._load_embedding_model(model, **kwargs)
        return embedding_model_instance.embed_query(text)
    
    def _load_llm_model(self, model: LLMModel, **kwargs: Any) -> Any:
        if model == self.LLMModel.GPT_3_5_TURBO:
            return ChatOpenAI(model=self.LLMModel.GPT_3_5_TURBO, **kwargs)
        elif model == self.LLMModel.GPT_4_OMNI:
            return ChatOpenAI(model=self.LLMModel.GPT_4_OMNI, **kwargs)
        elif model == self.LLMModel.GPT_4_OMNI_MINI:
            return ChatOpenAI(model=self.LLMModel.GPT_4_OMNI_MINI, **kwargs)
        else:
            raise ValueError(f"Unsupported LLM model: {model}")

    def _load_embedding_model(self, model: EmbeddingModel, **kwargs: Any) -> Any:
        if model == self.EmbeddingModel.OPENAI_TEXT_EMBEDDING_3_SMALL:
            return OpenAIEmbeddings(model=self.EmbeddingModel.OPENAI_TEXT_EMBEDDING_3_SMALL, **kwargs)
        elif model == self.EmbeddingModel.OPENAI_TEXT_EMBEDDING_3_LARGE:
            return OpenAIEmbeddings(model=self.EmbeddingModel.OPENAI_TEXT_EMBEDDING_3_LARGE, **kwargs)
        else:
            raise ValueError(f"Unsupported embedding model: {model}")   
    
    def _load_prompt_template(self, prompt: PromptTemplateTypes, has_structured_output: bool, system_message: Optional[str] = None, message_type: Optional[MessageType] = MessageType.default()) -> PromptTemplateTypes:
        if message_type == self.MessageType.HUMAN_SYSTEM:
                return ChatPromptTemplate.from_messages([
                    ("system", system_message),
                    ("human", prompt)
                ])
        elif message_type == self.MessageType.SIMPLE:
            return ChatPromptTemplate.from_template(prompt)
        else:
            raise ValueError(f"Unsupported message type: {message_type}")

class AgentTarget(str, Enum):
    NAVIGATION = "navigation"
    FILE_MANAGER = "file_manager"
    PLANNER = "planner"

class NavigationActionType(str, Enum):
    NAVIGATE = "navigate"
    SEARCH_TREE = "search_tree"

AllActionTypes = Union[NavigationActionType]

class BasePayload(BaseModel):
    action_type: AllActionTypes = Field(..., description="The type of action to perform")

class NavigatePayload(BasePayload):
    url: str = Field(..., description="The url to navigate to")
    query: Optional[str] = Field(None, description="The query to search for")

class SearchTreePayload(BasePayload):
    url: str = Field(..., description="The base url to navigate to")
    query: List[str] = Field(..., description="The queries to search for")

class NavigateResponse(BaseModel):
    url: str = Field(..., description="The url to navigate to")
    query: Optional[str] = Field(None, description="The query to search for")
    answer: str = Field(..., description="The answer to the query")

AllPayloads = Union[NavigatePayload, SearchTreePayload]

AllResponses = Union[NavigateResponse]


class TraceContextEntry(BaseModel):
    timestamp: str = Field(..., description="The timestamp of the entry")
    agent_name: AgentTarget = Field(..., description="The name of the agent that created the entry")
    context_id: str = Field(..., description="The id of the context")
    parent_context_id: Optional[str] = Field(None, description="The id of the parent context")


class TraceContext(BaseModel):
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique identifier for the trace")
    entries: List[TraceContextEntry] = Field(default_factory=list, description="The entries in the trace")
    def next_entry(self, agent_name: AgentTarget) -> TraceContextEntry:
        return TraceContextEntry(
            timestamp=datetime.now().isoformat(),
            agent_name=agent_name,
            context_id=str(uuid.uuid4()),
            parent_context_id=self.entries[-1].context_id if self.entries else None
        )

class AgentCommand(BaseModel): #MCP Input
    command_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique identifier for the command")
    agent_target: AgentTarget = Field(..., description="The target agent for the command")
    action_type: AllActionTypes = Field(..., description="The type of action to perform")
    payload: AllPayloads = Field(..., description="The payload for the command")
    context: Dict[str, Any] = Field(default_factory=dict, description="The context for the command")
    trace_context: TraceContext = Field(default_factory=TraceContext, description="The trace context for the command")
    

class AgentResponse(BaseModel): #MCP Output
    command_id: str = Field(..., description="The command id for the response")
    response_id: str = Field(..., description="The response id for the command")
    status: Literal["success", "failure"] = Field(..., description="The status of the command")
    response: Optional[AllResponses] = Field(default=None, description="The result of the command")
    error: Optional[str] = Field(None, description="The error message if the command failed")
    context: Dict[str, Any] = Field(..., description="The context for the response")
    trace_context: TraceContext = Field(default_factory=TraceContext, description="The trace context for the response")

    @classmethod
    def format_response_from_command(cls, command: AgentCommand,  response: AllResponses, error: Optional[str] = None) -> "AgentResponse":
        return cls(
            command_id=command.command_id,
            response_id=str(uuid.uuid4()),
            status="success" if error is None else "failure",
            response=response,
            error=error,
            context=command.context,
            trace_context=command.trace_context
        )
