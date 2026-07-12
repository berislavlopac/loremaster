from typing import cast

from st_copy_to_clipboard import st_copy_to_clipboard
import streamlit as st

from loremaster import scriptorium
from loremaster.config import settings


def main():
    st.title("Loremaster: A Character Generator")

    with st.sidebar:
        with st.form("inputs_form"):
            concept = st.text_area(
                label="Character Concept",
                placeholder=(
                    "Enter a description of your character concept, for example:"
                    " Fantasy warrior with a sword, getting ready to defend from an attack."
                ),
            )
            text_style = st.text_input(
                label="Textual style for the literary description",
                value=settings.DEFAULT_TEXT_STYLE,
            )
            paragraphs = st.number_input(
                label="Number of paragraphs in the literary description",
                value=settings.DEFAULT_PARAGRAPHS,
            )
            visual_style = st.text_input(
                label="Visual style for the generated image",
                value=settings.DEFAULT_VISUAL_STYLE,
            )
            submit_form = st.form_submit_button("Generate Character")

    if submit_form and concept:
        inputs = {
            "concept": concept,
            "text_style": text_style,
            "visual_style": visual_style,
            "paragraphs": paragraphs,
        }

        flow = scriptorium.LoreMasterFlow()

        with st.spinner("⌛ Generating new character..."):
            flow_output = cast(scriptorium.FlowOutputs, flow.kickoff(inputs=inputs))

        st.header("Description")
        st.markdown(flow_output.description)
        st_copy_to_clipboard(
            flow_output.description,
            before_copy_label="📋 Copy description",
            after_copy_label="✅ Copied!",
        )

        st.header("Literary Description")
        st.markdown(flow_output.literary_description)
        st_copy_to_clipboard(
            flow_output.literary_description,
            before_copy_label="📋 Copy literary description",
            after_copy_label="✅ Copied!",
        )

        st.header("Image")

        st.subheader("Image Prompt")
        st.markdown(flow_output.image_prompt)
        st_copy_to_clipboard(
            flow_output.image_prompt,
            before_copy_label="📋 Copy image prompt",
            after_copy_label="✅ Copied!",
        )

        st.subheader("Generated Image")
        st.image(str(flow_output.image_url))

    else:
        st.text("Waiting for a character concept!")


if __name__ == "__main__":
    main()
