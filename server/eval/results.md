# Evaluation results

<!-- hashing -->
## Retrieval — embedder `hashing`, 7 chunks from 6 documents, 28 questions

| mode | recall@1 | recall@3 | recall@5 | MRR | abstain on unanswerable | p50 latency |
|---|---|---|---|---|---|---|
| bm25 | 0.81 | 0.88 | 0.88 | 0.85 | 1.00 | 0.0 ms |
| dense | 0.81 | 0.96 | 1.00 | 0.89 | 1.00 | 0.1 ms |
| hybrid | 0.85 | 0.96 | 1.00 | 0.91 | 1.00 | 0.1 ms |

<!-- sentence-transformers -->
## Retrieval — embedder `sentence-transformers`, 7 chunks from 6 documents, 28 questions

| mode | recall@1 | recall@3 | recall@5 | MRR | abstain on unanswerable | p50 latency |
|---|---|---|---|---|---|---|
| bm25 | 0.81 | 0.88 | 0.88 | 0.85 | 1.00 | 0.0 ms |
| dense | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 7.9 ms |
| hybrid | 0.88 | 1.00 | 1.00 | 0.94 | 1.00 | 10.4 ms |

<!-- sentence-transformers+judge -->
## Retrieval — embedder `sentence-transformers`, 7 chunks from 6 documents, 28 questions

| mode | recall@1 | recall@3 | recall@5 | MRR | abstain on unanswerable | p50 latency |
|---|---|---|---|---|---|---|
| bm25 | 0.81 | 0.88 | 0.88 | 0.85 | 1.00 | 0.0 ms |
| dense | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 45.5 ms |
| hybrid | 0.88 | 1.00 | 1.00 | 0.94 | 1.00 | 33.3 ms |

## Generation — `ollama:llama3.1`, hybrid retrieval, 26 answerable questions

- expected keyword present in answer: **0.88**
- judged faithful to retrieved context: **0.92**

| id | keyword | faithful | answer |
|---|---|---|---|
| 1 | yes | yes | You have 30 days from the date of delivery [1]. |
| 2 | yes | yes | Refunds are typically issued within 5 business days of the warehouse receiving the item [1]. |
| 3 | yes | yes | According to [1], opened software, downloadable products and gift cards are not eligible for return. |
| 4 | yes | yes | Yes, if you're returning an item that's not defective, there is a flat ₹99 fee deducted from your refund [1]. However, return shipping is free for defective ite |
| 5 | yes | yes | Standard shipping is free on orders above ₹999 [1]. |
| 6 | yes | yes | The cutoff time for express shipping to be delivered the next business day is 2 pm [1]. |
| 7 | yes | yes | Kochi, Bengaluru, and Chennai [2]. Same-day delivery is available for orders placed before 11 am in these cities. |
| 8 | yes | yes | No, according to [1], you do not ship hazardous items such as lithium battery packs above 100 Wh by air; they go by ground instead. |
| 9 | yes | yes | Wait 24 hours and then contact support with your order number [1]. |
| 10 | yes | yes | The warranty on electronics is 12 months from the date of delivery [1]. |
| 11 | yes | yes | WR-2210 adds 24 months to the standard warranty for laptops and tablets [1]. |
| 12 | no | yes | No, according to [1], liquid damage is specifically excluded from the warranty coverage. |
| 13 | yes | yes | Repairs take 7 to 10 business days [1]. |
| 14 | yes | yes | [1] Cash on delivery is limited to orders under ₹10,000. Therefore, it is not allowed for a ₹15,000 order. |
| 15 | no | no | The context does not contain information about instalment options. |
| 16 | yes | yes | No, according to [1], invoices cannot be edited afterwards and therefore a company GSTIN must be entered before the order is placed. |
| 17 | yes | yes | The stock levels shown on the product page update every 15 minutes [1]. |
| 18 | yes | yes | An item marked "low stock" has fewer than 5 units left [1]. |
| 19 | yes | no | No, according to [1], a bulk order qualifies for a 7 percent discount only if it's more than 50 units of a single SKU. There is no mention of a discount for buy |
| 20 | yes | yes | The inventory categories are: electronics, accessories, furniture, stationery and consumables [1]. |
| 21 | yes | yes | The minimum password length is 12 characters [1]. |
| 22 | yes | yes | Accounts with admin access to the inventory require two-factor authentication (2FA) to be enabled [1]. |
| 23 | yes | yes | Your sessions expire after 24 hours of inactivity [2]. |
| 24 | yes | yes | If you suspect your account has been accessed by someone else, reset your password and contact support [1]. They can share 90 days of sign-in history with you o |
| 25 | no | yes | Yes, you can still get a refund if you paid by UPI [1]. The time it takes for a replacement to be delivered is not specified in the provided documents. |
| 28 | yes | yes | Extended cover WR-1105 adds 12 months to the standard warranty for headphones [2]. |
