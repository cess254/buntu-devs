import {defineField, defineType} from 'sanity'

export const stayType = defineType({
  name: 'stay',
  title: 'Stays',
  type: 'document',
  fields: [
    defineField({
      name: 'order',
      title: 'Order',
      type: 'number',
      validation: (Rule) => Rule.min(1),
    }),
    defineField({
      name: 'name',
      title: 'Name',
      type: 'string',
      validation: (Rule) => Rule.required(),
    }),
    defineField({
      name: 'category',
      title: 'Category',
      type: 'string',
      options: {
        list: [
          {title: 'Luxury Hotel', value: 'hotel'},
          {title: 'Premium House', value: 'house'},
        ],
        layout: 'radio',
      },
      validation: (Rule) => Rule.required(),
    }),
    defineField({
      name: 'city',
      title: 'City/Area',
      type: 'string',
    }),
    defineField({
      name: 'type',
      title: 'Property Type Label',
      type: 'string',
      description: 'Example: Short-stay luxury apartment, Boutique suites, Private furnished house.',
    }),
    defineField({
      name: 'highlight',
      title: 'Highlight Text',
      type: 'text',
      rows: 3,
      validation: (Rule) => Rule.required(),
    }),
    defineField({
      name: 'image',
      title: 'Cover Image',
      type: 'image',
      options: {hotspot: true},
      validation: (Rule) => Rule.required(),
    }),
  ],
  preview: {
    select: {
      title: 'name',
      subtitle: 'category',
      media: 'image',
    },
  },
})

