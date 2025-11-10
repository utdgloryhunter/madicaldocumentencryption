"""Homomorphic analytics LangChain agent compatible with the LangChain 1.x API."""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI


def build_homomorphic_agent(
    he_crypto,
    encrypted_records: Dict[str, Dict[str, object]],
):
    """Create a LangChain agent that can compute encrypted vital statistics."""

    available_vitals = sorted(
        {
            vital
            for vitals in encrypted_records.values()
            for vital in vitals.keys()
        }
    )

    def _iter_encrypted_values(vital_name: str) -> Iterable[object]:
        for vitals in encrypted_records.values():
            encrypted_value = vitals.get(vital_name)
            if encrypted_value is not None:
                yield encrypted_value

    def _compute_stats(operation: str, vital_name: str) -> Optional[float]:
        encrypted_values = list(_iter_encrypted_values(vital_name))
        if not encrypted_values:
            return None

        total_enc = he_crypto.public_key.encrypt(0)
        for value in encrypted_values:
            total_enc = total_enc + value

        total = he_crypto.decrypt(total_enc)

        if operation == "sum":
            return float(total)
        if operation == "average":
            return float(total) / len(encrypted_values)
        if operation == "count":
            return float(len(encrypted_values))
        raise ValueError(f"Unsupported operation: {operation}")

    def vital_stats_tool(operation: str, vital_name: str) -> str:
        """Compute homomorphic statistics over encrypted vital signs."""

        op = operation.lower().strip()
        if op == "mean":
            op = "average"
        if op not in {"sum", "average", "count"}:
            return (
                "I can currently compute only sum, average, or count over the encrypted vitals."
            )

        vital = vital_name.strip()
        if vital not in available_vitals:
            return (
                f"I do not have encrypted data for '{vital}'. Try one of: {', '.join(available_vitals)}."
            )

        result = _compute_stats(op, vital)
        if result is None:
            return f"No encrypted measurements available for {vital}."

        if op == "count":
            return f"There are {int(result)} encrypted measurements recorded for {vital}."

        label = "sum" if op == "sum" else "average"
        return f"The {label} of {vital} across the accessible encrypted records is {result:.2f}."

    tool_description = (
        "Perform privacy-preserving analytics over encrypted vital signs. "
        f"Available vitals: {', '.join(available_vitals)}. Use this tool to compute "
        "sum, average, or count without decrypting individual records."
    )

    tool = StructuredTool.from_function(
        func=vital_stats_tool,
        name="encrypted_vital_stats",
        description=tool_description,
    )

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo-0125")

    system_prompt = (
        "You are an encrypted analytics assistant. "
        "Use the provided tools to compute aggregate statistics over encrypted vital signs. "
        "Explain that results come from homomorphic computations. "
        "Only answer questions related to the available vital signs."
    )

    agent = create_agent(
        model=llm,
        tools=[tool],
        system_prompt=system_prompt,
    )

    return agent

