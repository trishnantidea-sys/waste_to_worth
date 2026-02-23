CREATE TABLE IF NOT EXISTS waste_posts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    weight DECIMAL(10,2) NOT NULL,
    status ENUM('open', 'picked_up') NOT NULL DEFAULT 'open',
    date_pickup DATETIME NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    waste_post_id INT NOT NULL,
    collector_id INT NOT NULL,
    final_weight DECIMAL(10,2) NOT NULL,
    point_earned INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
