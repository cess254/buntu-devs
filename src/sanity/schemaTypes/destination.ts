import {defineField, defineType} from 'sanity'

export const destinationType = defineType({
  name: 'destination',
  title: 'Destinations',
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
      title: 'Destination Name',
      type: 'string',
      validation: (Rule) => Rule.required(),
    }),
    defineField({
      name: 'region',
      title: 'Region / Country',
      type: 'string',
    }),
    defineField({
      name: 'kind',
      title: 'Type',
      type: 'string',
      options: {
        list: [
          {title: 'Airport', value: 'airport'},
          {title: 'City', value: 'city'},
          {title: 'Park', value: 'park'},
          {title: 'Country', value: 'country'},
          {title: 'Other', value: 'other'},
        ],
      },
    }),
    defineField({
      name: 'colorClass',
      title: 'Tailwind Color Class (optional)',
      type: 'string',
      description: 'Example: text-emerald-300',
    }),
    defineField({
      name: 'isFeatured',
      title: 'Featured',
      type: 'boolean',
      initialValue: false,
    }),
    defineField({
      name: 'isActive',
      title: 'Active',
      type: 'boolean',
      initialValue: true,
    }),
  ],
  preview: {
    select: {
      title: 'name',
      subtitle: 'region',
    },
  },
})

