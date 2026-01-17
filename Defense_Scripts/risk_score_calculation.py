# class RecipientRoleRisk:
#     def __init__(self, email_address, db_lookup_func, weights=(0.4, 0.3, 0.2, 0.1)):
#         """
#         Initialize with recipient email and database lookup function.
        
#         email_address: str
#         db_lookup_func: function that returns a dictionary with keys:
#                         ['access_level', 'dept_sensitivity', 'target_history', 'exposure', 'role']
#         weights: tuple, contribution of each factor (access_level, dept_sensitivity, target_history, exposure)
#         """
#         self.email_address = email_address
#         self.db_lookup_func = db_lookup_func
#         self.weights = weights

#     def calculate_risk(self):
#         """
#         Calculate the dynamic role risk score based on database factors.
#         Returns only the numeric risk score (0-100)
#         """
#         # Fetch role factors from the database
#         db_data = self.db_lookup_func(self.email_address)

#         if not db_data:
#             # Fallback for unknown users
#             db_data = {
#                 "access_level": 40,
#                 "dept_sensitivity": 40,
#                 "target_history": 0,
#                 "exposure": 50
#             }

#         # Dynamic role risk calculation
#         w1, w2, w3, w4 = self.weights
#         score = db_data["access_level"] * w1 \
#                 + db_data["dept_sensitivity"] * w2 \
#                 + db_data["target_history"] * w3 \
#                 + db_data["exposure"] * w4

#         return min(score, 100)

# usage in the api main directly to the api output
# def mock_db_lookup(email):
#     db = just read a defined database
# # Calculate risk score
# recipient_email = loop on the given emails 
# risk_calculator = RecipientRoleRisk(recipient_email, mock_db_lookup)
# score = risk_calculator.calculate_risk()
# print(score)
