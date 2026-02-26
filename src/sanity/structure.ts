import type {StructureResolver} from 'sanity/structure'

export const structure: StructureResolver = (S) =>
  S.list()
    .title('Content')
    .items([
      S.listItem()
        .title('Site Settings')
        .id('siteSettings')
        .child(S.document().schemaType('siteSettings').documentId('siteSettings')),
      S.divider(),
      S.documentTypeListItem('service').title('Services'),
      S.documentTypeListItem('stay').title('Stays'),
      S.documentTypeListItem('testimonial').title('Testimonials'),
      S.documentTypeListItem('tripHighlight').title('Trip Highlights'),
      S.documentTypeListItem('destination').title('Destinations'),
      S.documentTypeListItem('socialLink').title('Social Links'),
      S.documentTypeListItem('faqItem').title('FAQ Items'),
    ])
