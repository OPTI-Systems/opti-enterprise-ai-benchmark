# Industrial catalogue

The source is an ERP-derived catalogue of 200 products from a Romanian industrial distributor. T1 used two matched lots and 17 defined dimension categories. Fifteen categories appear in the reference. The task inputs contained product ID, SKU and description, with dimensions extracted from the description using all defined rules.

The reviewer examined all 200 descriptions. The reference contains 506 accepted product-dimension associations, including four added manually. T2 assigned relevance grades to all 2,000 query-product pairs. See the [dimension counts](../../data/dimension_type_counts.csv) and [search grades](../../data/search_grade_counts.csv).

[queries_public.csv](queries_public.csv) contains eight non-identifying query texts. The two client-specific SKU queries are redacted. Q10 was the intended no-match case. 

The [T2 prompt](../../prompts/T2.txt) prioritizes exact SKU matches and applies dimensional and other technical constraints. Compound minimum and maximum values do not automatically define a compatibility interval. Unknown attributes remain unknown. An empty list is appropriate when no match is justified.

The catalogue records, actual SKU strings, business-rule implementation, full input assembly and item-level judgments are withheld. 
