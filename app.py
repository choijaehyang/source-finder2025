# -*- coding: utf-8 -*-
line = f"① {site} — {url if url else '공식 URL 확인 중'} — {desc} (점수 {score})"
blocks.append(line)
st.write("\n".join(blocks))
st.dataframe(final_df[["category", "site_name", "url", "short_desc", "tags", "score"]].reset_index(drop=True), use_container_width=True)
else:
st.subheader("결과 (카테고리별 상위 K)")
grouped_blocks = []
grouped_tables = []
for cat, g in hit_df.groupby("category", sort=False):
topk = g.head(int(top_k)).copy()
grouped_blocks.append(f"\n**[{cat}]**")
for _, row in topk.iterrows():
site = row.get("site_name", "")
url = normalize_url(row.get("url", ""))
desc = row.get("short_desc", "")
score = f"{row['score']:.1f}"
grouped_blocks.append(f"① {site} — {url if url else '공식 URL 확인 중'} — {desc} (점수 {score})")
grouped_tables.append((cat, topk[["site_name", "url", "short_desc", "tags", "score"]]))
st.markdown("\n".join(grouped_blocks))
for cat, tdf in grouped_tables:
st.markdown(f"**{cat}**")
st.dataframe(tdf.reset_index(drop=True), use_container_width=True)


# URL 체크(옵션)
if do_url_check:
st.info("URL 상태 확인 중… (최대 수 초) — 너무 오래 걸리면 옵션을 끄세요.")
time_start = time.time()
sample_df = final_df if rank_mode == "Top N (카테고리 혼합)" else hit_df.groupby("category").head(int(top_k))
statuses = []
for _, row in sample_df.iterrows():
statuses.append(check_url_status(row.get("url", "")))
sample_df = sample_df.copy()
sample_df["url_status"] = statuses
st.dataframe(sample_df[["category", "site_name", "url", "url_status", "score"]].reset_index(drop=True), use_container_width=True)
st.caption(f"URL 체크 소요: {time.time() - time_start:.1f}s")


# 다운로드 제공
st.download_button(
label="결과 CSV 다운로드",
data=(final_df if rank_mode == "Top N (카테고리 혼합)" else hit_df.groupby("category").head(int(top_k))).to_csv(index=False).encode("utf-8-sig"),
file_name="mygpt_search_results.csv",
mime="text/csv",
)


# 요약(검색에 사용한 키워드/필터)
used_filters = []
if cat_select:
used_filters.append("카테고리:" + ", ".join(cat_select))
used_filters.append("모드:" + ("혼합TopN" if rank_mode.startswith("Top N") else "카테고리별TopK"))
used_filters.append(f"가중치(tfidf/sbert/tag/cat)={w_tfidf}/{w_sbert}/{w_tag}/{w_cat}")
st.markdown(
f"검색 키워드: **{query}** — 필터: {', '.join(used_filters)}"
)
else:
st.info("좌측 사이드바에서 검색어를 입력하고 ‘검색 실행’을 눌러 주세요. 기본 예시는 ‘핀테크 동향’입니다.")
