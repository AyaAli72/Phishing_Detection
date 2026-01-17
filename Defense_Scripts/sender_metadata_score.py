# import math
# from collections import Counter

# class SenderMetadataAnalyzer:
#     def __init__(self, email_address):
#         """
#         Initialize with sender email.
#         """
#         self.email_address = str(email_address).strip().lower()
#         self.metadata = self.parse_email_identity(self.email_address)

#     @staticmethod
#     def parse_email_identity(email_address):
#         """
#         Neutral parser for ANY email address (sender or receiver).
#         No assumptions. No comparisons. No risk logic.
#         """
#         result = {
#             "raw": email_address,
#             "valid": False,
#             "local_part": None,
#             "domain": None,
#             "tld": None
#         }

#         if "@" not in email_address:
#             return result

#         local_part, domain = email_address.split("@", 1)

#         if not local_part or not domain or "." not in domain:
#             return result

#         tld = domain.split(".")[-1]

#         result.update({
#             "valid": True,
#             "local_part": local_part,
#             "domain": domain,
#             "tld": tld
#         })

#         return result

#     @staticmethod
#     def calculate_entropy(text):
#         if not text:
#             return 0
#         counter = Counter(text)
#         length = len(text)
#         entropy = 0
#         for count in counter.values():
#             p = count / length
#             entropy -= p * math.log2(p)
#         return entropy

#     def sender_metadata_risk(self):
#         """
#         Calculate a risk score from sender metadata ONLY.
#         Neutral, no hard-coded TLDs or comparisons.
#         """
#         metadata = self.metadata
#         risk_score = 0
#         reasons = []

#         if not metadata["valid"]:
#             risk_score += 40
#             reasons.append("Invalid email format")
#             return {
#                 "score": min(risk_score, 100),
#                 "label": "Likely Phishing",
#                 "reasons": reasons
#             }

#         domain = metadata["domain"]
#         tld = metadata["tld"]

#         domain_length = len(domain)
#         risk_score += min(domain_length, 50) * 1
#         reasons.append(f"Domain length: {domain_length}")

#         hyphen_count = domain.count("-")
#         risk_score += min(hyphen_count * 5, 20)
#         reasons.append(f"Hyphen count: {hyphen_count}")

    
#         entropy = self.calculate_entropy(domain)
#         risk_score += min(int(entropy * 10), 30)
#         reasons.append(f"Domain entropy: {round(entropy,2)}")
        
#         tld_length = len(tld)
#         risk_score += min(tld_length * 2, 10)
#         reasons.append(f"TLD length: {tld_length}")

#         # Final classification
#         if risk_score >= 60:
#             label = "Likely Phishing"
#         elif risk_score >= 30:
#             label = "Suspicious"
#         else:
#             label = "Low Risk"

#         return {
#             "score": min(risk_score, 100),
#             "label": label,
#             "entropy": round(entropy, 2),
#             "reasons": reasons
#         }

#usage: will be added to the phishing_evaluator.py to get combined with the output of the max score of the 2 models we have to get the total output needed
# sender_email = df["sender"]  # assuming df["sender"] is one value here
# analyzer = SenderMetadataAnalyzer(sender_email)
# result = analyzer.sender_metadata_risk()
# print(result)
