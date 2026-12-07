#include <fstream>
#include <nlohmann/json.hpp>
#include <print>
import FuzeDBI;
using nlohmann::json;

const std::string BOARD = "mu";

	/*
	is_op BOOLEAN NOT NULL,
	id INTEGER PRIMARY KEY,
	timestamp INTEGER NOT NULL,
	name TEXT NOT NULL,
	comment TEXT NOT NULL,
	title TEXT)
	*/
struct ValidatedPost {
	bool is_op;
	int id;
	int sub_id;
	int thread_id;
	int timestamp;
	std::string name;
	std::optional<std::string> trip;
	std::optional<std::string> title;
	std::string comment;
};

ValidatedPost validatePost(json::reference post_json) {
	std::string id_as_string = post_json["num"];
	std::string sub_id_as_string = post_json["subnum"];
	std::string thread_id_as_string = post_json["thread_id"];
	std::optional<std::string> trip;
	if (post_json["trip"].is_null()) trip = {};
	else					  		  trip = post_json["trip"];
	std::optional<std::string> title;
	if (post_json["title"].is_null()) title = {};
	else					  		  title = post_json["title"];
	ValidatedPost validated(true, 
		std::stoi(id_as_string), 
		std::stoi(sub_id_as_string), 
		std::stoi(thread_id_as_string),
		post_json["timestamp"],
		post_json["name"].is_null() ? "" : post_json["name"],
		trip,
		title,
		post_json["comment"].is_null() ? "" : post_json["comment"]
	);
	return validated;
}

void addValidatedPostToDatabase(FuzeDBI::Connection* db, ValidatedPost post) {
	if (!post.is_op) std::print("\t");
	std::println("ID: {} \tName: {}", post.id, post.name);
	//add the post
	db->query<void>("INSERT INTO Post(is_op, id, sub_id, thread_id, timestamp, name, trip, comment, title, board) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)", post.is_op ? "TRUE" : "FALSE", post.id, post.sub_id, post.thread_id, post.timestamp, post.name, post.trip ? post.trip.value() : "NULL", post.comment, post.title ? post.title.value() : "NULL", BOARD);
}

void processThread(FuzeDBI::Connection* db, json::reference thread) {
	ValidatedPost op = validatePost(thread["op"]);
	addValidatedPostToDatabase(db, op);
	for (json::reference post : thread["posts"]) {
		addValidatedPostToDatabase(db, validatePost(post));
	}
	std::println("----Finished with thread {}", op.thread_id);
}


int main(int argc, char** argv) {
	if (argc != 2)
		throw new std::runtime_error("Must be called with one json file arg");
	std::string sqlite_file = "DMP_prod.sql";
	std::unique_ptr<FuzeDBI::Connection> db;
	db = std::make_unique<FuzeDBI::Connection>(sqlite_file);
	std::string filename = argv[1];
	std::println("Filename: {}", filename);
	std::ifstream f(filename);
	json data = json::parse(f);
	std::println("Parsing completed");
	for (json::reference thread : data) {
		// std::string op_name = thread.value("/op/name"_json_pointer, "");
		// std::print("thread: {}", thread.dump());
		processThread(db.get(), thread);
	}
	return 0;
}
