# core/listing_extractor.py

async def extract_listing_data(page):
    job_wrappers = await page.query_selector_all(".srp-jobtuple-wrapper")

    skills_list = []
    locations_list = []

    for wrapper in job_wrappers:
        # -------- SKILLS (row5) --------
        skills = []
        row5 = await wrapper.query_selector(".row5")
        if row5:
            items = await row5.query_selector_all("li")
            for item in items:
                text = (await item.inner_text()).strip()
                if text:
                    skills.append(text)

        skills_list.append(list(dict.fromkeys(skills)))

        # -------- LOCATION (row3 → loc-wrap) --------
        location = ""
        loc_span = await wrapper.query_selector(".row3 .loc-wrap span[title]")
        if loc_span:
            location = (await loc_span.get_attribute("title")).strip()

        locations_list.append(location)

    return skills_list, locations_list
