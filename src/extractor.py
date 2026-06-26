from typing import List, Literal, Dict, Any
from llama_index.core.indices.property_graph import (
    ImplicitPathExtractor,
    SimpleLLMPathExtractor,
    SchemaLLMPathExtractor
)
from llama_index.core.schema import TransformComponent
from llama_index.core import Settings

# -------------------------------------------------------------
# 1. Define strict schema entities and relationships for Schema Mode
# -------------------------------------------------------------
# Defining Literal types for strict checking
AllowedEntities = Literal[
    "PERSON", 
    "ORGANIZATION", 
    "PROJECT", 
    "TECHNOLOGY", 
    "TOPIC", 
    "ROLE", 
    "EVENT"
]

AllowedRelations = Literal[
    "WORKS_AT",        # PERSON -> ORGANIZATION
    "MEMBER_OF",       # PERSON -> ORGANIZATION
    "REPORTS_TO",      # PERSON -> PERSON
    "MANAGES",         # PERSON -> PERSON or PERSON -> PROJECT
    "CONTRIBUTES_TO",  # PERSON -> PROJECT
    "DEVELOPED_WITH",  # PROJECT -> TECHNOLOGY
    "USES",            # ORGANIZATION -> TECHNOLOGY or PERSON -> TECHNOLOGY
    "INTERESTED_IN",   # PERSON -> TOPIC
    "PART_OF",         # PROJECT -> ORGANIZATION or PROJECT -> PROJECT
    "ATTENDED",        # PERSON -> EVENT
    "DISCUSSED",       # EVENT -> TOPIC or EVENT -> PROJECT
    "RELATES_TO"       # general fallback relation
]

# Validation schema defines which relationships are valid between source and target entities.
# Keys are source entities, and values are the list of relations they can initiate.
VALIDATION_SCHEMA = {
    "PERSON": ["WORKS_AT", "MEMBER_OF", "REPORTS_TO", "MANAGES", "CONTRIBUTES_TO", "USES", "INTERESTED_IN", "ATTENDED", "RELATES_TO"],
    "ORGANIZATION": ["USES", "RELATES_TO"],
    "PROJECT": ["DEVELOPED_WITH", "PART_OF", "RELATES_TO"],
    "TECHNOLOGY": ["RELATES_TO"],
    "TOPIC": ["RELATES_TO"],
    "ROLE": ["RELATES_TO"],
    "EVENT": ["DISCUSSED", "RELATES_TO"]
}

def get_extractors(mode: str = "implicit", llm: Any = None) -> List[TransformComponent]:
    """
    Returns the list of knowledge graph extractors based on the requested mode.
    
    Args:
        mode (str): 'implicit' (schema-free, default LLM behavior),
                    'simple' (standard text-to-triplet LLM extraction), or
                    'schema' (strict predefined schema-based extraction).
        llm (Any): Optional LlamaIndex LLM instance. If None, uses Settings.llm.
        
    Returns:
        List[TransformComponent]: A list of LlamaIndex graph extractors.
    """
    active_llm = llm or Settings.llm
    
    if mode == "schema":
        print("Using strict SchemaLLMPathExtractor with predefined entity-relation schema.")
        schema_extractor = SchemaLLMPathExtractor(
            llm=active_llm,
            possible_entities=AllowedEntities,
            possible_relations=AllowedRelations,
            kg_validation_schema=VALIDATION_SCHEMA,
            strict=False  # Set to False to run soft validation/fallback, or True for zero tolerance.
        )
        return [schema_extractor]
        
    elif mode == "simple":
        print("Using SimpleLLMPathExtractor (flexible LLM-generated triplets).")
        return [SimpleLLMPathExtractor(llm=active_llm)]
        
    else:  # implicit mode
        print("Using ImplicitPathExtractor (combines implicit context paths from parsed sentences).")
        return [ImplicitPathExtractor(llm=active_llm)]
