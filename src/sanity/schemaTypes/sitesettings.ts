import {defineArrayMember, defineField, defineType} from 'sanity'

export const siteSettingsType = defineType({
  name: 'siteSettings',
  title: 'Site Settings',
  type: 'document',
  fields: [
    defineField({
      name: 'seo',
      title: 'SEO',
      type: 'object',
      fields: [
        defineField({name: 'siteTitle', title: 'Site Title', type: 'string'}),
        defineField({name: 'siteDescription', title: 'Site Description', type: 'text', rows: 3}),
        defineField({
          name: 'pages',
          title: 'Page Metadata',
          type: 'object',
          fields: [
            defineField({name: 'home', title: 'Home', type: 'object', fields: [defineField({name: 'title', title: 'Title', type: 'string'}), defineField({name: 'description', title: 'Description', type: 'text', rows: 2})]}),
            defineField({name: 'about', title: 'About', type: 'object', fields: [defineField({name: 'title', title: 'Title', type: 'string'}), defineField({name: 'description', title: 'Description', type: 'text', rows: 2})]}),
            defineField({name: 'services', title: 'Services', type: 'object', fields: [defineField({name: 'title', title: 'Title', type: 'string'}), defineField({name: 'description', title: 'Description', type: 'text', rows: 2})]}),
            defineField({name: 'highlights', title: 'Highlights', type: 'object', fields: [defineField({name: 'title', title: 'Title', type: 'string'}), defineField({name: 'description', title: 'Description', type: 'text', rows: 2})]}),
            defineField({name: 'contact', title: 'Contact', type: 'object', fields: [defineField({name: 'title', title: 'Title', type: 'string'}), defineField({name: 'description', title: 'Description', type: 'text', rows: 2})]}),
          ],
        }),
      ],
    }),
    defineField({
      name: 'brand',
      title: 'Brand',
      type: 'object',
      fields: [
        defineField({name: 'name', title: 'Brand Name', type: 'string'}),
        defineField({
          name: 'logoPath',
          title: 'Logo/Profile Image',
          type: 'image',
          options: {hotspot: true},
        }),
      ],
    }),
    defineField({
      name: 'availability',
      title: 'Availability',
      type: 'object',
      fields: [
        defineField({name: 'isAvailable', title: 'Currently Available', type: 'boolean', initialValue: true}),
        defineField({name: 'availableLabel', title: 'Available Label', type: 'string'}),
        defineField({name: 'unavailableLabel', title: 'Unavailable Label', type: 'string'}),
      ],
    }),
    defineField({
      name: 'contact',
      title: 'Contact',
      type: 'object',
      fields: [
        defineField({name: 'whatsappNumber', title: 'WhatsApp Number (international format)', type: 'string'}),
        defineField({name: 'email', title: 'Email', type: 'string'}),
      ],
    }),
    defineField({
      name: 'hero',
      title: 'Hero Section',
      type: 'object',
      fields: [
        defineField({
          name: 'homeBackgroundImage',
          title: 'Home Hero Background',
          type: 'image',
          options: {hotspot: true},
        }),
      ],
    }),
    defineField({
      name: 'featuredDestinations',
      title: 'Featured Destinations',
      type: 'array',
      of: [defineArrayMember({type: 'string'})],
    }),
    defineField({
      name: 'serviceCoverage',
      title: 'Service Coverage',
      type: 'object',
      fields: [
        defineField({name: 'initiallyVisibleCount', title: 'Initially Visible Destinations', type: 'number'}),
        defineField({
          name: 'destinations',
          title: 'All Destinations',
          type: 'array',
          of: [defineArrayMember({type: 'string'})],
        }),
      ],
    }),
    defineField({
      name: 'areasServed',
      title: 'Areas Served',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'name', title: 'Name', type: 'string'}),
            defineField({name: 'colorClass', title: 'Tailwind Color Class', type: 'string'}),
          ],
          preview: {
            select: {title: 'name', subtitle: 'colorClass'},
          },
        }),
      ],
    }),
    defineField({
      name: 'vehicle',
      title: 'Vehicle & Service Standard',
      type: 'object',
      fields: [
        defineField({name: 'model', title: 'Model Label', type: 'string'}),
        defineField({name: 'capacity', title: 'Capacity Label', type: 'string'}),
        defineField({
          name: 'details',
          title: 'Vehicle Details',
          type: 'array',
          of: [
            defineArrayMember({
              type: 'object',
              fields: [
                defineField({name: 'title', title: 'Title', type: 'string'}),
                defineField({name: 'description', title: 'Description', type: 'text', rows: 3}),
                defineField({name: 'image', title: 'Image', type: 'image', options: {hotspot: true}}),
              ],
              preview: {
                select: {title: 'title', subtitle: 'description', media: 'image'},
              },
            }),
          ],
        }),
      ],
    }),
    defineField({
      name: 'pricing',
      title: 'Pricing',
      type: 'object',
      fields: [
        defineField({name: 'showPricing', title: 'Show Pricing Section', type: 'boolean', initialValue: true}),
        defineField({name: 'sectionTitle', title: 'Pricing Title', type: 'string'}),
        defineField({name: 'sectionSubtitle', title: 'Pricing Subtitle', type: 'text', rows: 2}),
        defineField({
          name: 'plans',
          title: 'Pricing Plans',
          type: 'array',
          of: [
            defineArrayMember({
              type: 'object',
              fields: [
                defineField({name: 'name', title: 'Plan Name', type: 'string'}),
                defineField({name: 'price', title: 'Price', type: 'string'}),
                defineField({name: 'note', title: 'Note', type: 'string'}),
              ],
              preview: {select: {title: 'name', subtitle: 'price'}},
            }),
          ],
        }),
      ],
    }),
    defineField({
      name: 'servicesMedia',
      title: 'Service Videos',
      type: 'object',
      fields: [
        defineField({
          name: 'videos',
          title: 'Videos',
          type: 'array',
          of: [
            defineArrayMember({
              type: 'object',
              fields: [
                defineField({name: 'id', title: 'ID', type: 'number'}),
                defineField({name: 'title', title: 'Title', type: 'string'}),
                defineField({name: 'src', title: 'Video URL', type: 'url'}),
                defineField({name: 'poster', title: 'Poster Image', type: 'image', options: {hotspot: true}}),
              ],
              preview: {select: {title: 'title', media: 'poster'}},
            }),
          ],
        }),
      ],
    }),
    defineField({
      name: 'highlightStats',
      title: 'Highlight Stats',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'title', title: 'Title', type: 'string'}),
            defineField({name: 'value', title: 'Value', type: 'string'}),
            defineField({name: 'description', title: 'Description', type: 'string'}),
          ],
          preview: {select: {title: 'title', subtitle: 'value'}},
        }),
      ],
    }),
    defineField({
      name: 'proofImages',
      title: 'Rating Proof Images',
      type: 'object',
      fields: [
        defineField({name: 'uberRating', title: 'Uber Rating Image', type: 'image', options: {hotspot: true}}),
        defineField({name: 'boltRating', title: 'Bolt Rating Image', type: 'image', options: {hotspot: true}}),
      ],
    }),
    defineField({
      name: 'platformLogos',
      title: 'Platform Logos',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'name', title: 'Platform Name', type: 'string'}),
            defineField({name: 'logoPath', title: 'Logo', type: 'image', options: {hotspot: true}}),
          ],
          preview: {select: {title: 'name', media: 'logoPath'}},
        }),
      ],
    }),
    defineField({
      name: 'testimonials',
      title: 'Testimonials',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'id', title: 'ID', type: 'number'}),
            defineField({name: 'order', title: 'Order', type: 'number'}),
            defineField({name: 'quote', title: 'Quote', type: 'text', rows: 4}),
            defineField({name: 'author', title: 'Author', type: 'string'}),
            defineField({name: 'context', title: 'Context', type: 'string'}),
          ],
          preview: {select: {title: 'author', subtitle: 'context'}},
        }),
      ],
    }),
    defineField({
      name: 'trustStories',
      title: 'Trust Stories (Quote or Image)',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'id', title: 'ID', type: 'number'}),
            defineField({name: 'order', title: 'Order', type: 'number'}),
            defineField({
              name: 'type',
              title: 'Type',
              type: 'string',
              options: {
                list: [
                  {title: 'Quote', value: 'quote'},
                  {title: 'Image', value: 'image'},
                ],
                layout: 'radio',
              },
            }),
            defineField({name: 'quote', title: 'Quote', type: 'text', rows: 3}),
            defineField({name: 'author', title: 'Author', type: 'string'}),
            defineField({name: 'context', title: 'Context', type: 'string'}),
            defineField({name: 'image', title: 'Image', type: 'image', options: {hotspot: true}}),
            defineField({name: 'caption', title: 'Image Caption', type: 'string'}),
          ],
          preview: {select: {title: 'type', subtitle: 'caption', media: 'image'}},
        }),
      ],
    }),
    defineField({
      name: 'recentTrips',
      title: 'Recent Trips',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'id', title: 'ID', type: 'number'}),
            defineField({name: 'title', title: 'Title', type: 'string'}),
            defineField({name: 'route', title: 'Route', type: 'string'}),
            defineField({name: 'date', title: 'Date Label', type: 'string'}),
            defineField({name: 'image', title: 'Image', type: 'image', options: {hotspot: true}}),
          ],
          preview: {select: {title: 'title', subtitle: 'route', media: 'image'}},
        }),
      ],
    }),
    defineField({
      name: 'faqs',
      title: 'FAQs',
      type: 'array',
      of: [
        defineArrayMember({
          type: 'object',
          fields: [
            defineField({name: 'q', title: 'Question', type: 'string'}),
            defineField({name: 'a', title: 'Answer', type: 'text', rows: 3}),
          ],
          preview: {select: {title: 'q'}},
        }),
      ],
    }),
  ],
  preview: {
    prepare: () => ({title: 'Site Settings'}),
  },
})
