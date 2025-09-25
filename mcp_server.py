
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# TODO: Write a tool to read a doc ✅
@mcp.tool(
    name="read_doc_content",
    description= "read the content of the document and return it as string "
)
def read_document(doc_id:str=Field(description="Id of the document to read")):
    if doc_id not in docs:
        raise ValueError(f"Doc with {doc_id} not found")
    
    return docs[doc_id]
# TODO: Write a tool to edit a doc ✅
@mcp.tool(name="edit_doc_content", description="Edit a document by replacing a string in the documents content with a new string")
def edit_document(doc_id:str=Field(description="Id of the document that will be edited"),
                old_str:str=Field(description="The text to replace. Must match exactly includeing the whitespace"),
                new_str:str=Field(description="The new to insert in place of the old text")
                ):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    
    docs[doc_id]= docs[doc_id].replace(old_str, new_str)
    return docs[doc_id]
# TODO: Write a resource to return all doc id's ✅
@mcp.resource("docs://documents", mime_type="application/json")
def get_all_doc_ids():
    return list(docs.keys())
# TODO: Write a resource to return the contents of a particular doc ✅
@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def get_document_content(doc_id:str):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    
    return docs[doc_id]
# TODO: Write a prompt to rewrite a doc in markdown format ✅
@mcp.prompt(name="format", description="Rewrite the content of the document in markdown format.")
def rewrite_document_in_markdown(doc_id:str):
    content=get_document_content(doc_id)
    return[{"role":"user", "content":f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is: <document_id>{doc_id}</document_id>
The content of the document is: <content>{content}</content>

Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
Use the 'edit_document' tool to edit the document. After the document has been reformatted, please confirm the changes have been made.
"""}]

# TODO: Write a prompt to summarize a doc ✅
@mcp.prompt("summarize")
def summarize_document(doc_id:str):
    content=get_document_content(doc_id)
    return[{"role":"user", "content":f"Please summarize the following document:\n\n{content}"}]

if __name__ == "__main__":
    mcp.run(transport="stdio")
