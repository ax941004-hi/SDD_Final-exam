"""介面層：Gradio 網頁畫面，不包含 SQL、呼叫 Groq 或商業規則。"""
gr.Markdown("> 輸入書籍描述即可快速刊登，並支援依科目查詢與標記已售出。")

import gradio as gr

import config
import service


def handle_create(description: str) -> str:
    return service.create_listing(description)


def handle_query(category: str):
    return service.query_listings(category)


def handle_mark_sold(listing_id) -> str:
    return service.mark_sold(listing_id)


def build_app() -> gr.Blocks:
    service.initialize_system()

    with gr.Blocks(title="AI 二手教科書交換平台") as demo:
        gr.Markdown("# AI 二手教科書交換平台")

        with gr.Tab("刊登二手書"):
            description_input = gr.Textbox(
                label="刊登描述",
                placeholder="例如：微積分課本八成新，賣 300 元",
                lines=3,
            )
            create_btn = gr.Button("刊登", variant="primary")
            create_output = gr.Textbox(label="結果訊息", interactive=False)
            create_btn.click(
                fn=handle_create,
                inputs=description_input,
                outputs=create_output,
            )

        with gr.Tab("查詢"):
            category_dropdown = gr.Dropdown(
                label="科目類別",
                choices=[config.FILTER_ALL] + config.CATEGORIES,
                value=config.FILTER_ALL,
            )
            query_btn = gr.Button("查詢")
            query_message = gr.Textbox(label="查詢狀態", interactive=False)
            query_table = gr.Dataframe(
                headers=["編號", "書名", "類別", "書況", "價格（元）", "描述"],
                interactive=False,
            )
            query_btn.click(
                fn=handle_query,
                inputs=category_dropdown,
                outputs=[query_table, query_message],
            )

        with gr.Tab("標記已售出"):
            sold_id_input = gr.Number(
                label="刊登編號",
                precision=0,
            )
            sold_btn = gr.Button("標記為已售出", variant="stop")
            sold_output = gr.Textbox(label="結果訊息", interactive=False)
            sold_btn.click(
                fn=handle_mark_sold,
                inputs=sold_id_input,
                outputs=sold_output,
            )

    return demo


if __name__ == "__main__":
    app = build_app()
    app.launch()
