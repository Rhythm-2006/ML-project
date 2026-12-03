# Viva preparation
1. Why regression? Selling price is continuous numeric output.
2. Why remove EMI? It depends on listing price and would leak target information.
3. Why use the last price? Discounted entries show the previous price first, final listed price second.
4. Why group identical feature signatures? To avoid nearly identical feature rows crossing the held-out split.
5. Why choose MAE? It represents the typical absolute error in rupees and is less sensitive to extreme errors than RMSE.
6. Why use RMSE? It penalises large mistakes more strongly.
7. What does R² 0.8424 mean? The final model explains about 84.24% of price variance relative to the test-set mean; it is not percentage accuracy.
8. Why linear regression? It had the lowest validation MAE, not necessarily the highest R².
9. What is a decision tree? A recursive partition of the feature space; the leaf value is a mean training target.
10. What is a random forest? Multiple bootstrap-trained trees with feature subsampling, averaged together.
11. What is gradient boosting? Add trees sequentially to predict residuals and reduce loss.
12. Why hold test data out? It measures generalisation without tuning on that data.
13. Why one-hot encoding? Categorical values must not be interpreted as ordered numeric values.
14. What are limitations? Historical advertised prices, unknown scrape date, missing mechanical/condition variables, possible market shift.
15. Why different dataset? The supplied Cars24 file differs from the CarDekho proposal; the actual data contains brand, variant, model year, city, kilometres, fuel and drive mode.
16. Why custom models? No ML libraries were installed and downloads failed, so five offline educational models are used; a conventional library-based training path is provided but not executed.

## Final conventional results
XGBoost won five-fold grouped CV (MAE INR 88,266), using 300 estimators, max depth 6, learning rate 0.1. Held-out R2 0.9288, MAE INR 80,949, RMSE INR 143,633. Earlier offline results are historical baselines. XGBoost applies regularized sequential tree boosting.

## Overfitting and feature importance
XGBoost train R2 98.53%, CV R2 88.10%, test R2 92.88%. The training-CV gap suggests some overfitting. Permutation importance measures the MAE increase after shuffling a feature on training data. Residual equals actual minus predicted.
