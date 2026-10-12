-- 1. Unique buildings with employees.
SELECT DISTINCT building FROM employees;

-- 2. All buildings and their capacity.
SELECT * FROM buildings;

-- 3. Join movies with box-office records.
SELECT Title, Domestic_sales, International_sales
FROM Movies
JOIN Boxoffice ON Movies.Id = Boxoffice.Movie_id;

-- 4. Buildings without an employee assignment.
SELECT DISTINCT building_name, role
FROM buildings
LEFT JOIN employees ON building_name = building
WHERE role IS NULL;
