#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <queue>
#include <functional>

using namespace std;

// Represents one course in the catalog.
struct Course {
    string courseNumber;
    string title;
    vector<string> prerequisites;
};

// Binary Search Tree node used to store Course objects by course number.
struct Node {
    Course course;
    Node* left;
    Node* right;

    explicit Node(const Course& aCourse) : course(aCourse), left(nullptr), right(nullptr) {}
};

class BinarySearchTree {
private:
    Node* root;

    void insert(Node*& current, const Course& course) {
        if (current == nullptr) {
            current = new Node(course);
            return;
        }

        if (course.courseNumber < current->course.courseNumber) {
            insert(current->left, course);
        }
        else {
            insert(current->right, course);
        }
    }

    void inOrder(Node* current) const {
        if (current == nullptr) {
            return;
        }

        inOrder(current->left);
        cout << current->course.courseNumber << ", " << current->course.title << endl;
        inOrder(current->right);
    }

    Course* search(Node* current, const string& courseNumber) const {
        if (current == nullptr) {
            return nullptr;
        }

        if (courseNumber == current->course.courseNumber) {
            return &(current->course);
        }

        if (courseNumber < current->course.courseNumber) {
            return search(current->left, courseNumber);
        }

        return search(current->right, courseNumber);
    }

    void destroy(Node* current) {
        if (current == nullptr) {
            return;
        }

        destroy(current->left);
        destroy(current->right);
        delete current;
    }

public:
    BinarySearchTree() : root(nullptr) {}

    ~BinarySearchTree() {
        clear();
    }

    void insert(const Course& course) {
        insert(root, course);
    }

    Course* search(const string& courseNumber) const {
        return search(root, courseNumber);
    }

    void printInOrder() const {
        inOrder(root);
    }

    bool isEmpty() const {
        return root == nullptr;
    }

    void clear() {
        destroy(root);
        root = nullptr;
    }
};

string trim(const string& text) {
    size_t start = 0;
    while (start < text.size() && isspace(static_cast<unsigned char>(text[start]))) {
        ++start;
    }

    size_t end = text.size();
    while (end > start && isspace(static_cast<unsigned char>(text[end - 1]))) {
        --end;
    }

    return text.substr(start, end - start);
}

string toUpperCase(string text) {
    transform(text.begin(), text.end(), text.begin(), [](unsigned char ch) {
        return static_cast<char>(toupper(ch));
    });
    return text;
}


// Enhancement: a hash index + directed prerequisite graph, rebuilt after loading.
// The index gives expected O(1) lookup instead of walking the original BST.
class PrerequisiteGraph {
    unordered_map<string, Course> index;
    unordered_map<string, vector<string>> dependents;
public:
    void rebuild(const vector<Course>& courses) {
        index.clear(); dependents.clear();
        for (const auto& course : courses) index[course.courseNumber] = course;
        for (const auto& course : courses)
            for (const auto& pre : course.prerequisites)
                if (index.count(pre)) dependents[pre].push_back(course.courseNumber);
    }
    const Course* find(const string& id) const {
        auto it = index.find(toUpperCase(trim(id)));
        return it == index.end() ? nullptr : &it->second;
    }
    bool validate(string& error) const {
        for (const auto& pair : index)
            for (const auto& pre : pair.second.prerequisites)
                if (!index.count(pre)) {
                    error = "Missing prerequisite " + pre + " referenced by " + pair.first;
                    return false;
                }
        vector<string> order;
        if (!topologicalOrder(order)) { error = "Prerequisite cycle detected"; return false; }
        return true;
    }
    bool topologicalOrder(vector<string>& order) const {
        order.clear();
        unordered_map<string,size_t> indegree;
        for (const auto& pair : index) indegree[pair.first] = 0;
        for (const auto& pair : index) {
            unordered_set<string> unique(pair.second.prerequisites.begin(), pair.second.prerequisites.end());
            for (const auto& pre : unique) if (index.count(pre)) ++indegree[pair.first];
        }
        // Min-heap makes the result deterministic across unordered_map iteration orders.
        priority_queue<string,vector<string>,greater<string>> ready;
        for (const auto& pair : indegree) if (!pair.second) ready.push(pair.first);
        while (!ready.empty()) {
            string id=ready.top();ready.pop();order.push_back(id);
            auto it=dependents.find(id);
            if (it != dependents.end()) {
                unordered_set<string> unique(it->second.begin(), it->second.end());
                for (const auto& child : unique) if (--indegree[child] == 0) ready.push(child);
            }
        }
        return order.size() == index.size();
    }
    bool allPrerequisites(const string& requested, vector<string>& result, string& error) const {
        result.clear();
        string id=toUpperCase(trim(requested));
        if (!index.count(id)) {error="Unknown course: " + id;return false;}
        unordered_map<string,int> mark;
        function<bool(const string&)> dfs = [&](const string& current) -> bool {
            if (mark[current] == 1) {error="Cycle detected at " + current;return false;}
            if (mark[current] == 2) return true;
            mark[current]=1;
            for (const auto& pre : index.at(current).prerequisites) {
                if (!index.count(pre)) {error="Missing prerequisite " + pre;return false;}
                if (!dfs(pre)) return false;
            }
            mark[current]=2;
            if (current != id) result.push_back(current);
            return true;
        };
        return dfs(id);
    }
};

vector<string> splitCsvLine(const string& line) {
    vector<string> tokens;
    string token;
    stringstream stream(line);

    while (getline(stream, token, ',')) {
        tokens.push_back(trim(token));
    }

    return tokens;
}

bool loadCoursesFromFile(const string& fileName, BinarySearchTree& courseTree, PrerequisiteGraph& graph) {
    ifstream inputFile(fileName);

    if (!inputFile.is_open()) {
        cout << "Error: Could not open file '" << fileName << "'." << endl;
        return false;
    }

    vector<Course> parsedCourses;
    set<string> courseNumbers;
    string line;
    int lineNumber = 0;
    int skippedLines = 0;

    // Read and validate each line from the input file.
    while (getline(inputFile, line)) {
        ++lineNumber;

        if (trim(line).empty()) {
            continue;
        }

        vector<string> tokens = splitCsvLine(line);

        // Expected minimum format: courseNumber,title
        if (tokens.size() < 2) {
            cout << "Warning: Skipping malformed line " << lineNumber << "." << endl;
            ++skippedLines;
            continue;
        }

        Course course;
        course.courseNumber = toUpperCase(tokens[0]);
        course.title = tokens[1];

        if (course.courseNumber.empty() || course.title.empty()) {
            cout << "Warning: Skipping invalid line " << lineNumber
                 << " because a required field is missing." << endl;
            ++skippedLines;
            continue;
        }

        if (courseNumbers.count(course.courseNumber) > 0) {
            cout << "Warning: Duplicate course number found on line " << lineNumber
                 << ". Skipping duplicate entry for " << course.courseNumber << "." << endl;
            ++skippedLines;
            continue;
        }

        for (size_t i = 2; i < tokens.size(); ++i) {
            if (!tokens[i].empty()) {
                course.prerequisites.push_back(toUpperCase(tokens[i]));
            }
        }

        parsedCourses.push_back(course);
        courseNumbers.insert(course.courseNumber);
    }

    inputFile.close();

    // Start fresh each time the file is loaded.
    courseTree.clear();

    // Insert validated courses into the tree.
    for (const Course& course : parsedCourses) {
        courseTree.insert(course);
    }

    graph.rebuild(parsedCourses);

    // Report prerequisite references that do not exist in the file.
    for (const Course& course : parsedCourses) {
        for (const string& prerequisite : course.prerequisites) {
            if (courseNumbers.count(prerequisite) == 0) {
                cout << "Warning: " << course.courseNumber << " references missing prerequisite "
                     << prerequisite << "." << endl;
            }
        }
    }

    cout << parsedCourses.size() << " courses loaded successfully." << endl;
    if (skippedLines > 0) {
        cout << skippedLines << " line(s) were skipped due to errors." << endl;
    }

    return true;
}

void printCourseInformation(const BinarySearchTree& courseTree, const string& enteredCourseNumber) {
    string courseNumber = toUpperCase(trim(enteredCourseNumber));
    Course* course = courseTree.search(courseNumber);

    if (course == nullptr) {
        cout << "Course " << courseNumber << " was not found." << endl;
        return;
    }

    cout << course->courseNumber << ", " << course->title << endl;

    if (course->prerequisites.empty()) {
        cout << "Prerequisites: None" << endl;
        return;
    }

    cout << "Prerequisites: ";
    for (size_t i = 0; i < course->prerequisites.size(); ++i) {
        const string& prerequisiteNumber = course->prerequisites[i];
        Course* prerequisiteCourse = courseTree.search(prerequisiteNumber);

        if (prerequisiteCourse != nullptr) {
            cout << prerequisiteCourse->courseNumber << ", " << prerequisiteCourse->title;
        }
        else {
            cout << prerequisiteNumber;
        }

        if (i < course->prerequisites.size() - 1) {
            cout << "; ";
        }
    }

    cout << endl;
}

void printMenu() {
    cout << endl;
    cout << "Menu:" << endl;
    cout << "  1. Load Data Structure" << endl;
    cout << "  2. Print Course List" << endl;
    cout << "  3. Print Course" << endl;
    cout << "  4. Show All Prerequisites" << endl;
    cout << "  5. Show Valid Course Order" << endl;
    cout << "  9. Exit" << endl;
    cout << endl;
    cout << "What would you like to do? ";
}

int main() {
    BinarySearchTree courseTree;
    PrerequisiteGraph graph;
    int userChoice = 0;

    cout << "Welcome to the course planner." << endl;

    while (userChoice != 9) {
        printMenu();

        if (!(cin >> userChoice)) {
            cin.clear();
            cin.ignore(1000, '\n');
            cout << "Error: Please enter a valid menu option." << endl;
            continue;
        }

        cin.ignore(1000, '\n');

        switch (userChoice) {
        case 1: {
            string fileName;
            cout << "Enter the file name: ";
            getline(cin, fileName);
            fileName = trim(fileName);

            if (fileName.empty()) {
                cout << "Error: File name cannot be blank." << endl;
            }
            else {
                loadCoursesFromFile(fileName, courseTree, graph);
            }
            break;
        }
        case 2:
            if (courseTree.isEmpty()) {
                cout << "Error: Please load the course data first." << endl;
            }
            else {
                cout << endl;
                cout << "Here is a sample schedule:" << endl;
                courseTree.printInOrder();
            }
            break;
        case 3: {
            if (courseTree.isEmpty()) {
                cout << "Error: Please load the course data first." << endl;
                break;
            }

            string courseNumber;
            cout << "What course do you want to know about? ";
            getline(cin, courseNumber);
            cout << endl;
            printCourseInformation(courseTree, courseNumber);
            break;
        }
        case 4: {
            if (courseTree.isEmpty()) {cout << "Load courses first." << endl;break;}
            string id;cout << "Course number: ";getline(cin,id);
            vector<string> prerequisites;string error;
            if (!graph.allPrerequisites(id,prerequisites,error)) cout << "Error: " << error << endl;
            else {
                cout << "All prerequisites for " << toUpperCase(trim(id)) << ":" << endl;
                if (prerequisites.empty()) cout << "None" << endl;
                for (const auto& pre : prerequisites) {
                    const Course* c=graph.find(pre);
                    cout << pre << ", " << (c?c->title:"Unknown") << endl;
                }
            }
            break;
        }
        case 5: {
            if (courseTree.isEmpty()) {cout << "Load courses first." << endl;break;}
            string error;vector<string> order;
            if (!graph.validate(error)) cout << "Error: " << error << endl;
            else if (graph.topologicalOrder(order)) {
                cout << "Valid course order:" << endl;
                for (const auto& id : order) cout << id << ", " << graph.find(id)->title << endl;
            }
            break;
        }
        case 9:
            cout << "Thank you for using the course planner!" << endl;
            break;
        default:
            cout << userChoice << " is not a valid option." << endl;
            break;
        }
    }

    return 0;
}
