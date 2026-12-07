import PublicHeader from "../components/PublicHeader";
import PublicFooter from "../components/PublicFooter";
import PublicBookShelf from "../components/PublicBookShelf";
import ResourceCatalogue from "../components/ResourceCatalogue";
import { useSiteContent } from "../context/SiteContentContext";
import { useSectionStyle } from "../styles/sectionStyles";

export default function Library() {
  const { content } = useSiteContent();
  const sectionStyle = useSectionStyle("library");
  const libraryPage = content.publicPages?.library || {};
  const pageTitle = libraryPage.pageTitle;
  const sectionTitle = libraryPage.title;
  const introduction = libraryPage.introduction || [];

  return (
    <div className="public-page">
      <PublicHeader ariaLabel="Library navigation" />
      <main className="public-main view-enter section-styled" style={sectionStyle}>
        <div className="library-intro page-head">
          <div>
            <div className="overline">{content.library.overline}</div>
            <h1>{pageTitle}</h1>
            <p className="muted">{content.library.description}</p>
          </div>
        </div>

        <section className="library-guide panel" aria-labelledby="library-guide-title">
          <h2 id="library-guide-title">{sectionTitle}</h2>
          <div className="public-prose">
            {introduction.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
          </div>
        </section>

        <PublicBookShelf
          ui={libraryPage.ui}
          overline={content.library.booksOverline}
          title={content.library.booksTitle}
          description={content.library.booksDescription}
        />

        <ResourceCatalogue
          id="resources"
          ui={libraryPage.ui}
          className="library-catalogue"
          endpoint="/content/public/resources/"
          overline={content.library.resourcesOverline}
          title={content.library.resourcesTitle}
          description={content.library.resourcesDescription}
          headingLevel="h2"
        />
      </main>
      <PublicFooter />
    </div>
  );
}
