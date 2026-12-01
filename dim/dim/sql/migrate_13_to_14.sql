-- Add composite index on outputupdate (output_id, transaction) to prevent deadlocks
ALTER TABLE `outputupdate` ADD KEY `ix_output_id_transaction` (`output_id`, `transaction`);

UPDATE schemainfo SET version=14;
COMMIT;
