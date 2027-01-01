
-- YOUR CODE STARTS HERE
-- Write each result into the named table with SELECT ... INTO. Keep the column names and their order.
-- Start each task with DROP TABLE IF EXISTS, so that you can run the file again.
-- Task 1 (#T1: OrderID, CustomerID, Amount): shipped orders with Amount over 450, for CustomerID 1 to 500.

-- Task 2 (#T2: OrderID, Amount): the 20 largest returned orders. For equal amounts, take the lower OrderID first.

-- Task 3 (#T3: ShipmentID, Carrier): shipments of OrderID 1 to 1000 that did not go with UPS.
--        Keep the shipments with no carrier. Show them as Unknown.

-- Task 4 (#T4: CustomerID, Orders, TotalAmount): shipped orders for each customer. Keep totals over 13000.

-- Task 5 (#T5: Country, Orders, TotalAmount): orders with Amount over 400, for each country of the customer.

-- Task 6 (#T6: CustomerID, TotalAmount): customers whose total is above the average customer total.
--        Use all orders.

-- Task 7 (#T7: OrderID, Status, Amount): copy the orders of CustomerID 1 to 100.
--        Then delete the cancelled rows. Then change the Status returned to refunded.

-- Task 8 (#T8: MonthStart, Label, Orders): one row for each month of 2025.
--        MonthStart is the first day of the month as a DATE. Label is M01 to M12.
