ALTER TABLE meta_raw_files
ADD CONSTRAINT unique_platform_file_path
UNIQUE (platform, file_path);