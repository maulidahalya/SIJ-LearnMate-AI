"""
SIJ LearnMate AI
Visual Chat Integration
"""

import hashlib
import streamlit as st

from knowledge_retrieval import load_knowledge
from visual_retrieval import render_book_page, render_highlighted_page


def find_reference_pages(answer, selected_book):

    marker = "**Referensi buku:**"

    if marker not in answer:
        return []

    reference_text = answer.rsplit(marker, 1)[1]

    lines = {
        " ".join(line.strip().split())
        for line in reference_text.splitlines()
        if line.strip()
    }

    matches = {}

    for item in load_knowledge():

        if item.get("sumber") != selected_book:
            continue

        title = item.get("judul_buku", "")
        printed = item.get("halaman_buku")
        pdf = item.get("halaman_pdf")

        if pdf is None:
            continue

        if printed is not None:
            label = f"{title} - Halaman {printed}"
        else:
            label = f"{title} - Halaman PDF {pdf}"

        label = " ".join(label.split())

        if label in lines:

            matches.setdefault(label, {})[
                str(pdf)
            ] = item

    results = []

    for pages in matches.values():

        # Jangan menebak jika nomor halaman ambigu.
        if len(pages) == 1:
            results.append(next(iter(pages.values())))

    return results[:3]


def render_visual_sources(answer, selected_book, index):

    references = find_reference_pages(
        answer,
        selected_book
    )

    for metadata in references:

        source = metadata["sumber"]
        pdf = metadata["halaman_pdf"]
        printed = metadata.get("halaman_buku")

        title = metadata.get(
            "judul_buku", source
        )

        label = (
            f"Halaman {printed}"
            if printed is not None
            else f"Halaman PDF {pdf}"
        )

        unique = hashlib.sha256(
            f"{source}|{pdf}|{index}|{answer}".encode("utf-8")
        ).hexdigest()[:16]

        show = st.checkbox(
            f"Lihat halaman buku - {label}",
            key=f"visual_page_{unique}"
        )

        if not show:
            continue

        try:

            with st.spinner("Membuka halaman buku..."):

                highlight = None
                try:
                    highlight = render_highlighted_page(source, pdf, answer)
                except Exception as error:
                    print("Highlight error:", error)

                page_image = None if highlight else render_book_page(source, pdf)

            if highlight:

                heading = highlight.get("heading")
                st.markdown(
                    "**Bagian yang relevan"
                    + (f": {heading}**" if heading else "**")
                )
                st.image(
                    highlight["crop"],
                    caption=f"{title} | {label} (bagian yang disorot)",
                    use_container_width=True
                )

                with st.expander("Lihat halaman utuh"):
                    st.image(
                        highlight["page"],
                        caption=f"{title} | {label}. Kotak oranye = bagian yang relevan.",
                        use_container_width=True
                    )

                st.caption(f"Sumber asli: {title}. Halaman PDF {pdf}.")

            elif page_image:

                st.markdown("**Halaman buku asli**")

                st.image(
                    page_image,
                    caption=f"{title} | {label}",
                    use_container_width=True
                )

                st.caption(
                    f"Sumber asli: {title}. "
                    f"Halaman PDF {pdf}."
                )

            else:

                st.info(
                    "File buku belum ditemukan."
                )

        except Exception:

            st.info(
                "Halaman buku belum dapat ditampilkan."
            )

