ALTER TABLE `outputupdate` DROP KEY `ix_output_id_transaction`;

UPDATE schemainfo SET version=13;
COMMIT;
