## Topic 1

ScannedDeal inherits everything from the Deal class and adds one additional field called price_evidence.
Deal (Parent class)
product_description: str
price: float
url: str

Also contains the three validation methods.Inheritance

ScannedDeal (Child class)
product_description: str
price: float
url: str
price_evidence: str

Newly added field

All three validation methods are also inherited.

Real-life example:
Realistic RSS feed content
Suppose your AI receives the following product description:
Apple iPad 128GB — Originally $599.99, now $399.99. Save $200. Monthly financing available at $16.67.

Here, the AI encounters four monetary values:
Value Meaning Valid purchase price?
$599.99 Original price No
$399.99 Current purchase price Yes
$200 Savings amount No
$16.67 Monthly installment No

Although the AI is instructed to select the current purchase price, it can occasionally misunderstand complicated or poorly formatted RSS content. 2. Without price_evidence
Suppose the AI returns:
deal1 = Deal( product_description="Apple iPad 128GB", price=16.67, url="https://example.com/ipad")

Your existing price validation method is:
@field_validator("price")@classmethoddef check_price(cls, value): if not math.isfinite(value) or value <= 0: raise ValueError("Invalid price.") return value

Will this validation reject 16.67?

No. Because:

- 16.67 is a valid float.
- 16.67 is greater than zero.
- 16.67 is a finite number.
  The validation method checks whether the number is mathematically valid, not whether it represents the actual purchase price.

3. With price_evidence
   deal1 = ScannedDeal( product_description="Apple iPad 128GB", price=16.67, url="https://example.com/ipad", price_evidence="Monthly financing available at $16.67")

Now, an additional validation mechanism can examine the evidence and identify that $16.67 represents a monthly installment rather than the total purchase price.

## Topic 2

DealSelection class
class DealSelection(BaseModel): deals: list[ScannedDeal] = Field( description="Up to five products with clear actual purchase prices" )

This class is used to store multiple ScannedDeal objects inside a single object.
Understanding this line
deals: list[ScannedDeal]

Part Meaning
deals Name of the field
list A collection of multiple items
ScannedDeal Each item must follow the ScannedDeal model

Real-life example
Imagine your AI finds three products from different shopping websites.
DealSelection
deals: list[ScannedDeal]

deal1 — ScannedDealApple iPad
$399.99
Evidence: "available for $399.99"

deal2 — ScannedDealSamsung Smart TV
$299.99
Evidence: "now only $299.99"

deal3 — ScannedDealSony Headphones
$79.99
Evidence: "buy for $79.99"

3 ScannedDeal objects inside one DealSelection object. Illustrative products and prices.
Assuming you have already created these three ScannedDeal objects, you can store them together:
selection = DealSelection( deals=[deal1, deal2, deal3])

Now you can access all the products using a loop:
for deal in selection.deals: print(deal.product_description) print(deal.price)

Purpose: Collect multiple scanned products into one structured object.
