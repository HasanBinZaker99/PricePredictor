import os
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv
from models.deals import Deal
from data.sample_deals import SAMPLE_DEALS
from agents.messaging_agent import MessagingAgent,NotificationError

# Read variables from .env if the file exists
load_dotenv()

rag = None

def get_rag():
    global rag
    if rag is None:
        from services.rag_engine import RAGPricePredictor 
        rag = RAGPricePredictor()

    return rag

def load_sample_deals():
    rows = []
    for item in SAMPLE_DEALS:
        # Dictionary unpacking (**item): see Notes/app.py.md, Topic 1.
        deal = Deal(**item)
        rows.append([deal.product_description, deal.price,deal.url])
    status = f"Loaded {len(rows)} sample deals. These are examples, not live offers."
    return status, rows

def load_live_deals():
    try:
        from services.rss_deals import fetch_rss_deals
        deals, warnings = fetch_rss_deals()
        rows = [
            [deal["source"], deal["title"], deal["summary"],deal["url"]]
            for deal in deals 
        ]
        status = f"Loaded {len(rows)} Live RSS entries. Prices have not been extracted yet."
        if warnings:
            status += "\n" + "\n".join(warnings)
        return status,rows
    except Exception as error:
        return f"Could not load live RSS entries: {error}",[]

def reset_selection(details=""):
    """Match selection_outputs in the AI Scanner tab, in the same order."""
    # Details, visible estimate, comparison, saved estimate, notification status.
    return details, None, "", None, ""

def scan_priced_deals(source):
    """Return seven outputs: status, table, dropdown, state, and cleared selection outputs."""
    try:
        from agents.scanner_agent import ScannerAgent

        agent = ScannerAgent()
        is_sample = source == "Sample deals (no API key)"
        if not is_sample and source != "Live RSS + OpenAI":
            raise ValueError("Choose Sample deals or Live RSS + OpenAI.")
        selection = agent.sample_scan() if is_sample else agent.scan()
        records = []
        for deal in selection.deals:
            original = agent.sources[deal.url]
            records.append({
                **deal.model_dump(),
                "_sample": is_sample,
                "_source_title": original["title"],
                "_source_summary": original["summary"],
            })
        rows = [[d["product_description"], d["price"], d["price_evidence"], d["url"]] for d in records]
        choices = [(f"{i}. ${d['price']:.2f} - {d['product_description'][:65]}", d["url"])
                   for i, d in enumerate(records, 1)]
        status = (f"Loaded {len(rows)} sample deals. These are not live offers." if is_sample else
                  f"AI selected {len(rows)} products. Review the price evidence and source before comparing.")
        if agent.warnings:
            status += "\n" + "\n".join(agent.warnings)
        return status, rows, gr.update(choices=choices, value=None), records, *reset_selection()
    except Exception as error:
        return f"Scan could not finish: {error}", [], gr.update(choices=[], value=None), [], *reset_selection()


def find_selected_deal(selected_url, records):
    for record in records or []:
        if record.get("url") == selected_url:
            return record
    raise ValueError("Scan first, then select a deal from the dropdown.")


def show_selected_deal(selected_url, records):
    """Changing selection clears the previous estimate and notification status."""
    if not selected_url:
        return reset_selection()
    try:
        record = find_selected_deal(selected_url, records)
        label = "SAMPLE DATA - not a live offer\n" if record["_sample"] else "AI-selected source entry\n"
        details = (
            f"{label}{record['product_description']}\nOffered price: ${record['price']:.2f} USD\n"
            f"Price evidence: {record['price_evidence']}\n\n"
            f"Original title: {record['_source_title']}\nOriginal RSS summary: {record['_source_summary']}\n"
            f"Source: {record['url']}"
        )
        return reset_selection(details)
    except ValueError as error:
        return reset_selection(str(error))


def estimate_scanned_deal(selected_url, records):
    """Use the existing local RAG predictor; this button does not call OpenAI."""
    try:
        import math

        record = find_selected_deal(selected_url, records)
        estimate, _ = get_rag().estimate_price_locally(record["product_description"])
        estimate = float(estimate)
        if not math.isfinite(estimate) or estimate <= 0:
            raise ValueError("The local predictor did not return a valid positive price.")
        difference = estimate - record["price"]
        prefix = "Sample comparison. " if record["_sample"] else ""
        comparison = (
            f"{prefix}Local model estimate: ${estimate:.2f}; offered price: ${record['price']:.2f}. "
            f"Estimate minus offer: ${difference:.2f}. This compares against your RAG dataset."
        )
        estimate = round(estimate,2)

        return estimate, comparison, {"url" : selected_url,"estimate":estimate}
    except Exception as error:
        return None, f"Could not estimate the selected deal: {error}",None

def send_test_notification():
    try:
        return MessagingAgent().push("Test notification from your price predictor app.")
    except NotificationError as error:
        return str(error)  

def send_selected_deal(selected_url, records,saved_estimate):
    try:
        record = find_selected_deal(selected_url, records)
        estimate = None
        if saved_estimate and saved_estimate["url"] == record["url"]:
            estimate = saved_estimate["estimate"]

        return MessagingAgent().notify(
            record["product_description"],
            record["price"],
            estimate,
            record["url"],
            sample=record["_sample"],
        )
    except (ValueError, NotificationError) as error:
        return str(error)
     


def format_similar_products(products):
    lines = []
    for number, item in enumerate(products, start = 1):
        lines.append(
            f"{number}.{item['description']}\n"
            f" Price: ${item['price']:.2f} | "
            f"Category: {item['category']}\n"
        )
        # print("lines",lines)
        # print("\n".join(lines))
        # raise RuntimeError("DEBUG STOP: Lines printed successfully")
    return "\n".join(lines)


# Gradion is a python package that allows you to create web interface without manually writting.

def predict_price(description,mode):
    #raise RuntimeError(description,"User Description")
    if not description or not description.strip():
        return "Please enter a product description.", ""

    if mode == "Begineer Ensemble":
        return "This mode is not implemented in your uploaded project yet.",""
    if mode not in ("RAG only (begineer)","RAG + Frontier LLM"):
        return "Please select a supported prediction mode.",""
    try:   
        local_price, similar_products = get_rag().estimate_price_locally(description.strip())
    except Exception as error:
        return f"Price prediction could not run: {error}",""    
    #raise RuntimeError(local_price,similar_products)~
    retrieved_text = format_similar_products(similar_products)
    #raise RuntimeError(retrieved_text)
# f means formatted string that allows you to insert variables inside text.

# MODE 1:
    if mode == "RAG only (begineer)":
        result = (
            f"Estimated price: ${local_price:.2f}"
        )
        return result,retrieved_text
    if mode == "RAG + Frontier LLM":
        try:
            from agents.frontier_agent import predict_with_frontier_llm

            frontier_price = predict_with_frontier_llm(description.strip(),similar_products)
          
            return f"Estimated price: ${frontier_price:.2f}",retrieved_text
        except Exception as error:
            return (
                f"Reason: {error}", retrieved_text
            )
                                                                               
with gr.Blocks() as demo:

    description = gr.Textbox(
        label = "Product Description",
        placeholder= "Example: Shure professional USB podcast microphone",
        lines = 4
    )

    mode = gr.Radio(
        choices= [
            "RAG only (begineer)",
            "RAG + Frontier LLM",
          
        ],
        value= "RAG only (begineer)",
        label="Prediction Mode"
    )

    predict_button = gr.Button("Predict Price")
    prediction = gr.Textbox(
        label = "Prediction",
        lines = 6
    )
    similar_products = gr.Textbox(
        label = "5 similar products found by RAG",
        lines = 14,
    )
    predict_button.click(
        fn = predict_price,
        inputs = [description,mode],
        outputs= [prediction, similar_products]
    )
    with gr.Tab("Sample Deals"):
        load_button = gr.Button("Load Sample Deals", variant="primary")
        deal_status = gr.Textbox(label="Status", interactive=False)
        deals_table = gr.DataFrame(
            headers=["Product description", "Sample price (USD)","Example URL"],
            datatype= ["str","number","str"],
            value=[],
            # Interactive controls whether users can edit the table directly in your app.
            # interactive = true means users can view and edit the table's cells, false means cannot.
            interactive=False,
            # wrap means long text automatically continues onto the next line inside the same table cell.
            wrap=True,    
        )
        load_button.click( 
            fn = load_sample_deals,
            inputs=[],
            outputs=[deal_status,deals_table]
        )
    with gr.Tab("Live RSS"):
        live_button = gr.Button("load live RSS Deals",variant="primary")
        live_status = gr.Textbox(label="RSS status",lines = 3, interactive= False)
        live_table = gr.DataFrame( 
            headers=["Source","Product title","RSS summary","Deal URL"],
            datatype= ["str","str","str","str"],
            value=[],
            interactive=False,
            wrap= True,
        )
        live_button.click(
            fn = load_live_deals,
            inputs=[],
            outputs=[live_status, live_table],
        )
    with gr.Tab("AI Scanner"):
        gr.Markdown(
            "## Scan products and compare a selected deal\n"
            "Choose sample data to try the interface, or Live RSS + OpenAI to extract priced products. "
            "Live scanning uses your API account. Local comparison uses your existing RAG predictor."
        )
        scanner_source = gr.Radio(
            choices=["Sample deals (no API key)", "Live RSS + OpenAI"],
            value="Sample deals (no API key)", label="Scanner source",
        )
        scan_button = gr.Button("Scan Priced Deals", variant="primary")
        scan_status = gr.Textbox(label="Scanner status", lines=3, interactive=False)
        scanned_table = gr.Dataframe(
            headers=["Product description", "Offered price (USD)", "Price evidence", "Source URL"],
            datatype=["str", "number", "str", "str"], value=[], interactive=False, wrap=True,
            column_widths=["40%", "15%", "23%", "22%"],

        )
        scanned_records = gr.State([])
        selected = gr.Dropdown(choices=[], label="Select a deal", interactive=True)
        selected_details = gr.Textbox(label="Selected deal and original source text", lines=9, interactive=False)
        estimate_button = gr.Button("Estimate Selected Deal with Local RAG")
        selected_estimate = gr.Number(value=None, label="Local model estimate (USD)", precision=2, interactive=False)
        estimate_status = gr.Textbox(label="Comparison", lines=3, interactive=False)
        saved_estimate = gr.State(None)

        gr.Markdown(
            "### Phone notifications\n"
            "Send a test or share the selected offer with your Pushover devices. "
            "Estimate the deal first to include the comparison. "
            "Sample offers are labeled as tests."
        )
        with gr.Row():
            test_button = gr.Button("Send Test Notification")
            notify_button = gr.Button("Send Selected Deal to Phone", variant="primary")
        notification_status = gr.Textbox(label="Notification status", interactive=False)

        # Each scan or selection clears both the saved estimate and the old status.
        selection_outputs = [
            selected_details, selected_estimate, estimate_status,
            saved_estimate, notification_status,
        ]
        scan_button.click(
            fn=scan_priced_deals, inputs=[scanner_source],
            outputs=[scan_status, scanned_table, selected, scanned_records,
                     *selection_outputs],
        )
        selected.change(
            fn=show_selected_deal, inputs=[selected, scanned_records],
            outputs=[*selection_outputs],
        )
        estimate_button.click(
            fn=estimate_scanned_deal, inputs=[selected, scanned_records],
            outputs=[selected_estimate, estimate_status,saved_estimate],
        )
        test_button.click(
            fn=send_test_notification, inputs=[], outputs=notification_status,
            api_visibility="private",
        )
        notify_button.click(
            fn=send_selected_deal, inputs=[selected, scanned_records, saved_estimate],
            outputs=notification_status, api_visibility="private",
        )


if __name__ == "__main__":
    demo.launch(share=False)