import {type SchemaTypeDefinition} from 'sanity'

import {destinationType} from './destination'
import {faqItemType} from './faqItem'
import {serviceType} from './service'
import {socialLinkType} from './socialLink'
import {siteSettingsType} from './sitesettings'
import {stayType} from './stay'
import {testimonialType} from './testimonial'
import {tripHighlightType} from './tripHighlight'

export const schema: {types: SchemaTypeDefinition[]} = {
  types: [
    siteSettingsType,
    serviceType,
    stayType,
    testimonialType,
    tripHighlightType,
    socialLinkType,
    destinationType,
    faqItemType,
  ],
}
