# Zaid Rahil

A responsive personal portfolio with project pages, an About page and a dated journal.

Open site/index.html in a browser, or run python3 -m http.server 3000 --directory site.

## Personalize it

Edit content/portfolio.json to change the name, introduction, biography, projects or journal. Add a journal entry with a unique lowercase slug, an ISO date, a title, a summary and paragraphs. Run python3 build.py to regenerate the HTML. The journal lists recent entries first. Publish the contents of site/ with any static host.

The first project documents this website. The biography and first journal entry are editable starter copy based on the portfolio brief.

## Project artifacts and routes

The two masthead details are screenshots of earlier versions of this portfolio. The first is cropped to show the Fieldnotes title. The second records the revision with Zaid’s name.

The homepage, project, journal and About pages use one reading layout. Earlier links under paper/, studio/, nocturne/ and crimson/ still open the corresponding pages. The project’s related_entry slug links the project and journal entry in both directions.

The avatar is an AI-assisted 4:3 adaptation of the supplied Monkey D. Luffy illustration. The design uses locally hosted DM Sans for headings and navigation, Spectral for prose and IBM Plex Mono for small labels. The fonts and licenses are in site/assets/.
