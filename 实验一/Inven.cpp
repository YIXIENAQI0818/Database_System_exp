#include <iostream>
#include <string>
#include <unordered_map>
#include <ctime>
#include <utility>
#include <iomanip>
#include <sstream>
#include <fstream>
#include <vector> 

using namespace std;

enum class Optype { Purchase, Sale };

struct Inventory 
{
    int Inventory_NO;
    string Inventory_Name;
    int Inventory_Quantity;
    Inventory* next = nullptr;
};

struct Category 
{
    string Category_Name;
    Inventory* First = nullptr;
    Category* next = nullptr;
};

struct Record 
{
    int Operating_NO;
    string Operating_Name;
    string Operating_category;
    Optype Operating_type;
    string Operating_person;
    tm Operating_Date{};
    int Operating_Quantity;
    Record* next = nullptr;
    bool update = false;
};

class Inventory_system 
{
private:
    Category* head_category = nullptr; 
    Record* head_record = nullptr;  
    unordered_map<int, pair<Category*, Inventory*>> NoIndex; 

    static time_t to_time_t_local(tm t) 
    {
        t.tm_isdst = -1;
        return std::mktime(&t);
    }

    static string tmToString(const tm& t) 
    {
        std::ostringstream os;
        os << setfill('0')
           << setw(2) << (t.tm_year % 100) << "/"
           << setw(2) << (t.tm_mon + 1)    << "/"
           << setw(2) << t.tm_mday << " "
           << setw(2) << t.tm_hour << ":"
           << setw(2) << t.tm_min  << ":"
           << setw(2) << t.tm_sec;
        return os.str();
    }

    static bool parseDateTime(const string& s, tm& out) 
    {
        istringstream iss1(s);
        out = tm{};
        iss1 >> get_time(&out, "%y/%m/%d %H:%M:%S");
        if (!iss1.fail())
            return true;

        istringstream iss2(s);
        out = tm{};
        iss2 >> get_time(&out, "%Y/%m/%d %H:%M:%S");
        if (!iss2.fail()) 
            return true;

        return false;
    }

    static bool checkValidTime(const tm& input) 
    {
        tm temp = input;
        tm backup = input;
        temp.tm_isdst = -1;
        time_t tt = mktime(&temp);
        if (tt == -1) 
            return false;
        if (temp.tm_year != backup.tm_year ||
            temp.tm_mon  != backup.tm_mon  ||
            temp.tm_mday != backup.tm_mday ||
            temp.tm_hour != backup.tm_hour ||
            temp.tm_min  != backup.tm_min  ||
            temp.tm_sec  != backup.tm_sec)
            return false;

        return true;
    }

    static bool tmInRange(const tm& x, const tm* from, const tm* to) 
    {
        time_t tx = to_time_t_local(x);
        if (from) 
        { 
            if (tx < to_time_t_local(*from)) 
                return false; 
        }
        if (to)   
        { 
            if (tx > to_time_t_local(*to))  
                return false; 
        }

        return true;
    }

    static bool cmpInv(const Inventory* a, const Inventory* b, bool desc) 
    {
        if (a->Inventory_Quantity != b->Inventory_Quantity)
            return desc ? (a->Inventory_Quantity > b->Inventory_Quantity)
                        : (a->Inventory_Quantity < b->Inventory_Quantity);
        return a->Inventory_NO < b->Inventory_NO;
    }

    static Inventory* mergeTwo(Inventory* a, Inventory* b, bool desc) 
    {
        Inventory dummy;
        Inventory* tail = &dummy;
        while (a && b) 
        {
            if (cmpInv(a, b, desc)) 
            { 
                tail->next = a; 
                a = a->next; 
            }
            else                    
            { 
                tail->next = b; 
                b = b->next; 
            }
            tail = tail->next;
        }
        tail->next = a ? a : b;
        return dummy.next;
    }

    static Inventory* splitMid(Inventory* head) 
    {
        if (!head || !head->next) 
            return nullptr;
        Inventory* slow = head;
        Inventory* fast = head->next;
        while (fast && fast->next) 
        { 
            slow = slow->next; 
            fast = fast->next->next; 
        }
        Inventory* right = slow->next;
        slow->next = nullptr;
        return right;
    }

    static Inventory* mergeSortByQty(Inventory* head, bool desc) 
    {
        if (!head || !head->next) 
            return head;
        Inventory* right = splitMid(head);
        Inventory* leftSorted  = mergeSortByQty(head,  desc);
        Inventory* rightSorted = mergeSortByQty(right, desc);
        return mergeTwo(leftSorted, rightSorted, desc);
    }

    Category* findCategory(const string& Name) const 
    {
        for (Category* c = head_category->next; c; c = c->next) 
        {
            if (c->Category_Name == Name) 
                return c;
        }
        return nullptr;
    }

    static Category* findPrevCategory(Category* head_category, Category* target) 
    {
        if (!head_category || !target) 
            return nullptr;
        Category* prev = head_category;
        while (prev && prev->next != target) 
            prev = prev->next;

        return prev;
    }

    static Inventory* findPrevInventory(Category* cat, Inventory* inv) 
    {
        if (!cat || !inv) 
            return nullptr;
        Inventory* prev = nullptr;
        for (Inventory* cur = cat->First; cur; prev = cur, cur = cur->next) 
        {
            if (cur == inv) 
                return prev;
        }
        return nullptr;
    }

    bool recordFeasible(const Record* record) 
    {
        auto it = NoIndex.find(record->Operating_NO);
        if (it != NoIndex.end()) 
        {
            auto [cat, inv] = it->second;
            if (record->Operating_type == Optype::Sale &&
                inv->Inventory_Quantity < record->Operating_Quantity) 
            {
                cout << "Error: Can't sale. Not enough inventory!\n";
                return false;
            }
            if (cat->Category_Name != record->Operating_category ||
                inv->Inventory_Name != record->Operating_Name) 
            {
                cout << "Error: Record info mismatch with existing inventory!\n";
                return false;
            }
        } 
        else 
        {
            if (record->Operating_type == Optype::Sale) 
            {
                cout << "Error: Can't sale. No such inventory!\n";
                return false;
            }
        }
        return true;
    }

    static void printOneRecord(const Record* r) 
    {
        cout << "[NO:" << r->Operating_NO << "] "
             << (r->Operating_type == Optype::Purchase ? "Purchase" : "Sale")
             << "  Name=" << r->Operating_Name
             << "  Cat="  << r->Operating_category
             << "  Qty="  << r->Operating_Quantity
             << "  By="   << r->Operating_person
             << "  At="   << tmToString(r->Operating_Date)
             << "\n";
    }


    static string escape(const string& s) 
    {
        bool need = s.find_first_of(",\"\n") != string::npos;
        if (!need) 
            return s;
        string out = "\"";
        for (char c : s) 
        { 
            if (c == '"') 
                out += "\"\""; 
            else 
                out += c; 
        }
        out += "\"";
        return out;
    }

    static bool parseCSVLine(const string& line, vector<string>& out) 
    {
        out.clear();
        bool inq = false;
        string cur;
        for (size_t i = 0; i < line.size(); ++i) 
        {
            char c = line[i];
            if (inq) 
            {
                if (c == '"') 
                {
                    if (i + 1 < line.size() && line[i + 1] == '"') 
                    {
                        cur.push_back('"'); 
                        ++i;
                    } 
                    else
                        inq = false;
                } 
                else 
                    cur.push_back(c);
            } else {
                if (c == '"') 
                    inq = true;
                else if (c == ',') 
                { 
                    out.push_back(cur); 
                    cur.clear(); 
                }
                else 
                    cur.push_back(c);
            }
        }
        out.push_back(cur);
        return true;
    }

    void saveProducts(const string& path = "products.csv") 
    {
        ofstream ofs(path);
        if (!ofs) 
            return;
        ofs << "category,name,no,quantity\n";
        for (Category* c = head_category->next; c; c = c->next) 
        {
            for (Inventory* inv = c->First; inv; inv = inv->next) 
            {
                ofs << escape(c->Category_Name) << ","
                    << escape(inv->Inventory_Name) << ","
                    << inv->Inventory_NO << ","
                    << inv->Inventory_Quantity << "\n";
            }
        }
    }

    void saveRecords(const string& path = "records.csv") 
    {
        ofstream ofs(path);
        if (!ofs) 
            return;
        ofs << "no,name,category,type,person,datetime,quantity\n";
        for (Record* r = head_record->next; r; r = r->next) 
        {
            ofs << r->Operating_NO << ","
                << escape(r->Operating_Name) << ","
                << escape(r->Operating_category) << ","
                << (r->Operating_type == Optype::Purchase ? "Purchase" : "Sale") << ","
                << escape(r->Operating_person) << ","
                << escape(tmToString(r->Operating_Date)) << ","
                << r->Operating_Quantity << "\n";
        }
    }

    void loadProducts(const string& path = "products.csv") 
    {
        ifstream ifs(path);
        if (!ifs) 
            return;
        string line; 
        getline(ifs, line);
        vector<string> cols;
        while (getline(ifs, line)) 
        {
            if (line.empty()) 
                continue;
            parseCSVLine(line, cols);
            if (cols.size() != 4) 
                continue;
            string cat = cols[0];
            string name = cols[1];
            int no = stoi(cols[2]);
            int qty = stoi(cols[3]);
            addInventory(cat, no, name, qty);
        }
    }

    void loadRecords(const string& path = "records.csv") 
    {
        ifstream ifs(path);
        if (!ifs) 
            return;
        string line; 
        getline(ifs, line);
        vector<string> cols;
        while (getline(ifs, line)) 
        {
            if (line.empty()) 
                continue;
            parseCSVLine(line, cols);
            if (cols.size() != 7) 
                continue;
            int no = stoi(cols[0]);
            string name = cols[1];
            string cat = cols[2];
            string typeStr = cols[3];
            string person = cols[4];
            string dtStr = cols[5];
            int qty = stoi(cols[6]);

            tm t{};
            if (!parseDateTime(dtStr, t) || !checkValidTime(t)) 
                continue;
            Optype tp = (typeStr == "Purchase" ? Optype::Purchase : Optype::Sale);

            // 加到记录链表（不重复应用库存）
            Record* rec = new Record;
            rec->Operating_NO = no;
            rec->Operating_Name = name;
            rec->Operating_category = cat;
            rec->Operating_type = tp;
            rec->Operating_person = person;
            rec->Operating_Date = t;
            rec->Operating_Quantity = qty;
            rec->update = true;
            rec->next = nullptr;

            Record* cur = head_record;
            while (cur->next) 
                cur = cur->next;
            cur->next = rec;
        }
    }

public:
    Inventory_system() 
    {
        head_category = new Category;
        head_category->Category_Name = "[HEAD]";
        head_category->First = nullptr;
        head_category->next = nullptr;

        head_record = new Record;
        head_record->Operating_Name = "[HEAD]";
        head_record->next = nullptr;
    }

    ~Inventory_system() 
    {
        Category* c = head_category;
        while (c) 
        {
            Category* nc = c->next;
            Inventory* inv = c->First;
            while (inv) 
            {
                Inventory* ninv = inv->next;
                delete inv;
                inv = ninv;
            }
            delete c;
            c = nc;
        }
        Record* r = head_record;
        while (r) 
        {
            Record* nr = r->next;
            delete r;
            r = nr;
        }
    }


    void loadFromFiles() 
    {
        loadProducts("products.csv");
        loadRecords("records.csv");
    }
    void saveToFiles() 
    {
        saveProducts("products.csv");
        saveRecords("records.csv");
    }

    bool addInventory(const string& category_name, int inventory_no,
                      const string& inventory_name, int inventory_quantity) 
    {
        if (inventory_quantity < 0) 
            return false;
        if (NoIndex.find(inventory_no) != NoIndex.end()) 
            return false;

        Category* cat = findCategory(category_name);
        if (!cat) 
        {
            cat = new Category;
            cat->Category_Name = category_name;
            cat->First = nullptr;
            cat->next = head_category->next;
            head_category->next = cat;
        }
        Inventory* inv = new Inventory;
        inv->Inventory_NO = inventory_no;
        inv->Inventory_Name = inventory_name;
        inv->Inventory_Quantity = inventory_quantity;
        inv->next = cat->First;
        cat->First = inv;

        NoIndex[inventory_no] = {cat, inv};
        cat->First = mergeSortByQty(cat->First, true);
        return true;
    }

    bool removeInventory(int inventory_no) 
    {
        auto it = NoIndex.find(inventory_no);
        if (it == NoIndex.end()) 
            return false;
        auto [cat, inv] = it->second;
        if (!cat || !inv) 
            return false;
        Inventory* prev = findPrevInventory(cat, inv);
        if (!prev)
            cat->First = inv->next;
        else 
            prev->next = inv->next;
        delete inv;
        NoIndex.erase(it);

        if (!cat->First) 
        {
            Category* prevC = findPrevCategory(head_category, cat);
            if (prevC) 
                prevC->next = cat->next;
            delete cat;
        }
        return true;
    }

    void showCategory() const 
    {
        cout << "== Categories ==\n";
        for (Category* c = head_category->next; c; c = c->next) 
        {
            cout << "- " << c->Category_Name << "\n";
        }
    }

    void showInventoryAtCategory(const string& category_name, bool desc = true) 
    {
        Category* cat = findCategory(category_name);
        if (!cat) 
        { 
            cout << "Category not found.\n"; 
            return; 
        }
        cat->First = mergeSortByQty(cat->First, desc);
        cout << "== " << category_name << " ("
             << (desc ? "desc" : "asc") << ") ==\n";
        for (Inventory* inv = cat->First; inv; inv = inv->next) 
        {
            cout << "No: " << inv->Inventory_NO
                 << "  Name: " << inv->Inventory_Name
                 << "  Qty: " << inv->Inventory_Quantity << "\n";
        }
    }

    bool addRecordAndApply(int NO, const string& Name, const string& CategoryName,
                           Optype type, const string& person,
                           const tm& t, int quantity) 
    {
        if (quantity <= 0) 
        { 
            cout << "Error: Quantity must be positive\n"; 
            return false; 
        }
        if (!checkValidTime(t)) 
        { 
            cout << "Error: Invalid datetime\n"; 
            return false; 
        }

        Record* rec = new Record;
        rec->Operating_NO = NO;
        rec->Operating_Name = Name;
        rec->Operating_category = CategoryName;
        rec->Operating_type = type;
        rec->Operating_person = person;
        rec->Operating_Date = t;
        rec->Operating_Quantity = quantity;
        rec->update = false;
        rec->next = nullptr;

        if (!recordFeasible(rec)) 
        { 
            delete rec; 
            return false; 
        }

        auto it = NoIndex.find(NO);
        if (type == Optype::Purchase) 
        {
            if (it == NoIndex.end()) 
            {
                if (!addInventory(CategoryName, NO, Name, quantity))
                {
                    cout << "Error: Add inventory failed (duplicate NO?)\n";
                    delete rec; 
                    return false;
                }
            } 
            else 
            {
                auto [cat, inv] = it->second;
                inv->Inventory_Quantity += quantity;
                cat->First = mergeSortByQty(cat->First, true);
            }
        } 
        else 
        {
            if (it == NoIndex.end()) 
            { 
                cout << "Error: No such inventory.\n"; 
                delete rec; 
                return false; 
            }
            auto [cat, inv] = it->second;
            if (inv->Inventory_Quantity < quantity) 
            { 
                cout << "Error: Stock not enough.\n"; 
                delete rec;
                return false; 
            }
            inv->Inventory_Quantity -= quantity;
            cat->First = mergeSortByQty(cat->First, true);
        }

        rec->update = true; 
        Record* cur = head_record;
        while (cur->next) 
            cur = cur->next;
        cur->next = rec;
        return true;
    }

    void queryRecordsByNO(int NO, const tm* from = nullptr, const tm* to = nullptr,
                          const string& person = "") const 
    {
        bool found = false;
        for (Record* r = head_record->next; r; r = r->next) 
        {
            if (r->Operating_NO != NO) 
                continue;
            if (!person.empty() && r->Operating_person != person) 
                continue;
            if (!tmInRange(r->Operating_Date, from, to)) 
                continue;
            printOneRecord(r);
            found = true;
        }
        if (!found) 
            cout << "(no records matched)\n";
    }

    void queryRecordsAll(const tm* from = nullptr, const tm* to = nullptr,
                         const string& person = "") const 
    {
        bool found = false;
        for (Record* r = head_record->next; r; r = r->next) 
        {
            if (!person.empty() && r->Operating_person != person) 
                continue;
            if (!tmInRange(r->Operating_Date, from, to)) 
                continue;
            printOneRecord(r);
            found = true;
        }
        if (!found) 
            cout << "(no records matched)\n";
    }

    int salesSummary(const tm* from = nullptr, const tm* to = nullptr,
                     const string& categoryFilter = "") const 
    {
        long long sum = 0;
        for (Record* r = head_record->next; r; r = r->next) 
        {
            if (r->Operating_type != Optype::Sale) 
                continue;
            if (!categoryFilter.empty() && r->Operating_category != categoryFilter) 
                continue;
            if (!tmInRange(r->Operating_Date, from, to)) 
                continue;
            sum += r->Operating_Quantity;
        }
        cout << "Sales summary"
             << (categoryFilter.empty() ? "" : (" for category '" + categoryFilter + "'"))
             << ": " << sum << "\n";
        return static_cast<int>(sum);
    }

    void AddRecordInteractive() {
        int NO, qty;
        string name, cat, typeStr, person;
        string dateToken, timeToken;

        cout << "Enter: NO Name Category Type(Purchase/Sale or P/S) Person Date(YY/MM/DD) Time(HH:MM:SS) Quantity\n";
        if (!(cin >> NO >> name >> cat >> typeStr >> person >> dateToken >> timeToken >> qty)) 
        {
            cout << "Input error.\n";
            return;
        }
        Optype tp;
        if (typeStr == "Purchase" || typeStr == "P" || typeStr == "p") 
            tp = Optype::Purchase;
        else if (typeStr == "Sale" || typeStr == "S" || typeStr == "s") 
            tp = Optype::Sale;
        else 
        { 
            cout << "Error: Illegal type\n"; 
            return; 
        }

        tm t{};
        string dt = dateToken + " " + timeToken;
        if (!parseDateTime(dt, t) || !checkValidTime(t)) 
        {
            cout << "Error: Illegal datetime\n"; 
            return;
        }

        if (!addRecordAndApply(NO, name, cat, tp, person, t, qty)) 
        {
            cout << "Add record failed.\n";
        } 
        else 
        {
            cout << "Record added and inventory updated.\n";
        }
    }
};

static void printMenu() 
{
    cout << "\n===== Inventory System =====\n"
         << "1. Show categories\n"
         << "2. Show inventories by category (desc)\n"
         << "3. Add inventory\n"
         << "4. Remove inventory by NO\n"
         << "5. Add record (Purchase/Sale)\n"
         << "6. Query records by product NO (with optional time/person)\n"
         << "7. Query all records (with optional time/person)\n"
         << "8. Sales summary (all or by category, with time range)\n"
         << "9. Save & Exit\n"
         << "Select: ";
}

static bool readRange(tm* from, tm* to) 
{
    cout << "Enter time range (enter '-' to skip). Example: 25/09/01 00:00:00\n";
    string a, b;
    cout << "From: "; 
        cin >> a;
    if (a != "-") 
    {
        string a2; 
        cin >> a2;
        string s = a + " " + a2;
        tm t{};
        istringstream iss(s);
        iss >> get_time(&t, "%y/%m/%d %H:%M:%S");
        if (iss.fail()) 
        {
            istringstream iss2(s);
            iss2 >> get_time(&t, "%Y/%m/%d %H:%M:%S");
            if (iss2.fail()) 
            { 
                cout << "Bad time.\n"; 
                return false; 
            }
        }
        t.tm_isdst = -1;
        time_t tt = mktime(&t);
        if (tt == -1) 
        { 
            cout << "Bad time.\n"; 
            return false; 
        }
        *from = t;
    } 
    else 
    {
        from->tm_year = -1;
    }

    cout << "To  : "; 
    cin >> b;
    if (b != "-") 
    {
        string b2; 
        cin >> b2;
        string s = b + " " + b2;
        tm t{};
        istringstream iss(s);
        iss >> get_time(&t, "%y/%m/%d %H:%M:%S");
        if (iss.fail()) 
        {
            istringstream iss2(s);
            iss2 >> get_time(&t, "%Y/%m/%d %H:%M:%S");
            if (iss2.fail()) 
            { 
                cout << "Bad time.\n";
                return false; 
            }
        }
        t.tm_isdst = -1;
        time_t tt = mktime(&t);
        if (tt == -1) 
        { 
            cout << "Bad time.\n"; 
            return false; 
        }
        *to = t;
    } 
    else 
    {
        to->tm_year = -1;
    }
    return true;
}

int main() {
    Inventory_system sys;
    sys.loadFromFiles();

    while (true) 
    {
        printMenu();
        int op; 
        if (!(cin >> op)) 
            break;

        if (op == 1) 
        {
            sys.showCategory();
        } 
        else if (op == 2) 
        {
            cout << "Category name: ";
            string cat; cin >> cat;
            sys.showInventoryAtCategory(cat, true);
        } 
        else if (op == 3) 
        {
            cout << "Enter: Category Name NO Quantity\n";
            string cat, name; 
            int no, qty;
            cin >> cat >> name >> no >> qty;
            if (sys.addInventory(cat, no, name, qty))
                cout << "Added.\n";
            else
                cout << "Add failed.\n";
        } 
        else if (op == 4) 
        {
            cout << "Enter NO to remove: ";
            int no; 
            cin >> no;
            if (sys.removeInventory(no)) 
                cout << "Removed.\n";
            else 
                cout << "Remove failed.\n";
        } 
        else if (op == 5) 
        {
            sys.AddRecordInteractive();
        } 
        else if (op == 6) 
        {
            cout << "Enter: NO  person('-' to skip)\n";
            int no; string person; 
            cin >> no >> person;
            tm from{}, to{}; 
            bool ok = readRange(&from, &to);
            if (!ok) 
                continue;
            tm* pFrom = (from.tm_year == -1 ? nullptr : &from);
            tm* pTo   = (to.tm_year   == -1 ? nullptr : &to);
            if (person == "-") 
                person.clear();
            sys.queryRecordsByNO(no, pFrom, pTo, person);
        } 
        else if (op == 7) 
        {
            cout << "Enter: person('-' to skip)\n";
            string person; 
            cin >> person;
            tm from{}, to{}; 
            bool ok = readRange(&from, &to);
            if (!ok) 
                continue;
            tm* pFrom = (from.tm_year == -1 ? nullptr : &from);
            tm* pTo   = (to.tm_year   == -1 ? nullptr : &to);
            if (person == "-") 
                person.clear();
            sys.queryRecordsAll(pFrom, pTo, person);
        } 
        else if (op == 8) 
        {
            cout << "Enter category (or '*' for all): ";
            string cat; 
            cin >> cat;
            tm from{}, to{}; 
            bool ok = readRange(&from, &to);
            if (!ok) 
                continue;
            tm* pFrom = (from.tm_year == -1 ? nullptr : &from);
            tm* pTo   = (to.tm_year   == -1 ? nullptr : &to);
            if (cat == "*") 
                cat.clear();
            sys.salesSummary(pFrom, pTo, cat);
        } 
        else if (op == 9) 
        {
            sys.saveToFiles();
            cout << "Saved. Bye.\n";
            break;
        } 
        else 
        {
            cout << "Unknown option.\n";
        }
    }
    return 0;
}
